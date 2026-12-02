from dotenv import load_dotenv
load_dotenv()

import os, re, uuid, io, calendar
from pathlib import Path
from datetime import date, datetime
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from pypdf import PdfReader
from .database import Base, engine, get_db
from .models import User, Bill, Subscription, Upload, CashFlowTransaction, AuditLog, RecoveryItem, ApprovalRequest
from .schemas import RegisterIn, LoginIn, UserOut, BillIn, BillOut, BillStatusIn, SubscriptionIn, SubscriptionOut, TransactionIn, TransactionOut, SubscriptionPaymentIn, RecoveryIn, RecoveryOut, RecoveryStatusIn, ApprovalIn, ApprovalOut, ApprovalDecisionIn
from .security import hash_password, verify_password, create_token, current_user
print("STARTUP CHECK 1: Before importing agent", flush=True)
from .agent import chat_with_agent
print("STARTUP CHECK 2: Agent imported successfully", flush=True)
from pydantic import BaseModel, Field, model_validator

class AgentMessage(BaseModel):
    role: str = Field(pattern=r"^(user|assistant)$")
    content: str = Field(min_length=1, max_length=6000)

class AgentChatIn(BaseModel):
    messages: list[AgentMessage] = Field(min_length=1, max_length=12)
    language: str = Field(default='auto', pattern=r'^(auto|en|hi|mr|hinglish)$')

    @model_validator(mode="after")
    def require_user_turn(self):
        if self.messages[-1].role != "user":
            raise ValueError("The latest message must be from the user")
        return self

print("STARTUP CHECK 3: Before database table creation", flush=True)
Base.metadata.create_all(bind=engine)
print("STARTUP CHECK 4: Database tables created", flush=True)
app = FastAPI(title="BillWise AI API", version="2.0.0")
@app.get("/debug/groq")
def debug_groq_connection():
    import os
    import json
    import urllib.request
    import urllib.error

    api_key = os.getenv("OPENAI_API_KEY", "")
    base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")

    if not api_key:
        return {"status": "error", "message": "OPENAI_API_KEY is missing"}

    req = urllib.request.Request(
        base + "/models",
        headers={"Authorization": "Bearer " + api_key},
        method="GET"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return {"status": "success", "http_status": response.status}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        return {"status": "error", "http_status": e.code, "detail": detail}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
 
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://homingo-hackathon-billwise-ai.vercel.app"
]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET","POST","PATCH","DELETE","OPTIONS"], allow_headers=["Authorization","Content-Type"])

def audit(db, user, action, entity_type="", entity_id=""):
    db.add(AuditLog(owner_id=user.id, action=action, entity_type=entity_type, entity_id=str(entity_id)))

def owned_or_404(db, model, record_id, user):
    row = db.query(model).filter(model.id == record_id, model.owner_id == user.id).first()
    if not row: raise HTTPException(404, "Record not found")
    return row

def advance_renewal_date(current, cycle):
    cycle = (cycle or "Monthly").lower()
    if cycle == "weekly":
        from datetime import timedelta
        return current + timedelta(days=7)
    months = 12 if cycle == "yearly" else 3 if cycle == "quarterly" else 1
    month_index = current.month - 1 + months
    year = current.year + month_index // 12
    month = month_index % 12 + 1
    day = min(current.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def sync_bill_cashflow(db, user, bill, previous_status=None):
    """Keep bill-paid expenses in sync with Cash Flow without duplicating entries."""
    source_key = f"bill:{bill.id}"
    was_paid = (previous_status or "").lower() in ("paid", "completed")
    is_paid = (bill.status or "").lower() in ("paid", "completed")
    linked = db.query(CashFlowTransaction).filter(
        CashFlowTransaction.owner_id == user.id,
        CashFlowTransaction.source == source_key,
    ).first()
    if is_paid and not linked:
        db.add(CashFlowTransaction(
            owner_id=user.id,
            title=f"Paid bill: {bill.title}",
            kind="expense",
            category=bill.category or "Bills",
            amount=bill.amount,
            transaction_date=date.today(),
            note=f"Automatically recorded when bill #{bill.id} was marked paid.",
            source=source_key,
        ))
    elif is_paid and linked:
        linked.title = f"Paid bill: {bill.title}"
        linked.category = bill.category or "Bills"
        linked.amount = bill.amount
    elif not is_paid and linked:
        db.delete(linked)

def sync_recovery_cashflow(db, user, recovery):
    """Record recovered money as income only after the user marks it received."""
    source_key = f"recovery:{recovery.id}"
    linked = db.query(CashFlowTransaction).filter(
        CashFlowTransaction.owner_id == user.id,
        CashFlowTransaction.source == source_key,
    ).first()
    if recovery.status == "Received" and not linked:
        db.add(CashFlowTransaction(
            owner_id=user.id,
            title=f"Recovery received: {recovery.title}",
            kind="income",
            category="Refunds & recoveries",
            amount=recovery.amount,
            transaction_date=recovery.received_date or date.today(),
            note=f"Recorded when recovery item #{recovery.id} was marked received.",
            source=source_key,
        ))
    elif recovery.status == "Received" and linked:
        linked.title = f"Recovery received: {recovery.title}"
        linked.amount = recovery.amount
        linked.transaction_date = recovery.received_date or date.today()
    elif recovery.status != "Received" and linked:
        db.delete(linked)


def guess_bill_fields(text, filename):
    lines = [re.sub(r"\s+", " ", x).strip() for x in text.splitlines() if x.strip()]
    amount = None
    patterns = [
        r"(?:total\s*(?:amount)?|amount\s*due|grand\s*total|payable|amount\s*to\s*pay)\s*[:₹Rs.]*\s*([0-9,]+(?:\.[0-9]{1,2})?)",
        r"₹\s*([0-9,]+(?:\.[0-9]{1,2})?)",
        r"\bRs\.?\s*([0-9,]+(?:\.[0-9]{1,2})?)",
    ]
    for pattern in patterns:
        matches = re.findall(pattern, text, flags=re.I)
        if matches:
            try:
                amount = float(matches[-1].replace(",", ""))
                break
            except ValueError:
                pass

    def parse_date(value):
        value = value.strip().replace(".", "")
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y", "%d-%b-%Y", "%d-%B-%Y"):
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue
        return None

    date_value = None
    # Prefer the date explicitly labelled as the due date, not the bill/issue date.
    for index, line in enumerate(lines):
        if re.search(r"\bdue\s*date\b", line, flags=re.I):
            same_line = re.split(r"due\s*date\s*[:：]?", line, flags=re.I, maxsplit=1)
            candidates = same_line[1:] + lines[index + 1:index + 3]
            for candidate in candidates:
                match = re.search(r"\b(\d{1,2}[ /-][A-Za-z]{3,9}[ /-]\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{4})\b", candidate)
                if match:
                    date_value = parse_date(match.group(1))
                    if date_value:
                        break
            if date_value:
                break
    if not date_value:
        for candidate in re.findall(r"\b(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{4}|\d{1,2} [A-Za-z]{3,9} \d{4})\b", text):
            date_value = parse_date(candidate)
            if date_value:
                break

    provider = lines[0][:180] if lines else ""
    title_line = next((x for x in lines[:12] if re.search(r"\bbill\b", x, flags=re.I) and not re.search(r"test document", x, flags=re.I)), "")
    title = (title_line.split("·")[0].strip()[:180] if title_line else (Path(filename).stem[:180] or "Uploaded bill"))
    return {"title": title, "provider": provider, "amount": amount, "due_date": date_value, "category": "Other", "status": "Pending"}

@app.get("/")
def root(): return {"service":"BillWise AI API", "status":"ok", "version":"2.0.0", "docs":"/docs", "health":"/health"}
@app.get("/health")
def health(): return {"status":"ok", "service":"BillWise AI"}

@app.post("/agent/chat")
def agent_chat(data: AgentChatIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Run the authenticated user's financial assistant with scoped read-only tools."""
    try:
        result = chat_with_agent([m.model_dump() for m in data.messages], db, user, language=data.language)
        audit(db, user, "agent.chat", "agent", user.id)
        db.commit()
        return result
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

@app.post("/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = str(data.email).lower()
    if db.query(User).filter(User.email == email).first(): raise HTTPException(409, "An account with this email already exists")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    audit(db, user, "account.registered", "user", user.id); db.commit()
    return {"access_token":create_token(user.id), "token_type":"bearer", "user":UserOut.model_validate(user)}
@app.post("/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == str(data.email).lower()).first()
    if not user or not verify_password(data.password, user.password_hash): raise HTTPException(401, "Incorrect email or password")
    audit(db, user, "account.login", "user", user.id); db.commit()
    return {"access_token":create_token(user.id), "token_type":"bearer", "user":UserOut.model_validate(user)}
@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)): return user

@app.get("/bills", response_model=list[BillOut])
def list_bills(db: Session=Depends(get_db), user: User=Depends(current_user)):
    return db.query(Bill).filter(Bill.owner_id==user.id).order_by(Bill.due_date.asc()).all()
@app.post("/bills", response_model=BillOut)
def create_bill(data: BillIn, db: Session=Depends(get_db), user: User=Depends(current_user)):
    bill=Bill(**data.model_dump(), owner_id=user.id); db.add(bill); db.flush(); sync_bill_cashflow(db,user,bill); audit(db,user,"bill.created","bill",bill.id); db.commit(); db.refresh(bill); return bill
@app.patch("/bills/{bill_id}", response_model=BillOut)
def update_bill(bill_id:int, data:BillIn, db:Session=Depends(get_db), user:User=Depends(current_user)):
    bill=owned_or_404(db,Bill,bill_id,user)
    previous_status=bill.status
    for k,v in data.model_dump().items(): setattr(bill,k,v)
    sync_bill_cashflow(db,user,bill,previous_status)
    audit(db,user,"bill.updated","bill",bill.id); db.commit(); db.refresh(bill); return bill

@app.patch("/bills/{bill_id}/status", response_model=BillOut)
def update_bill_status(bill_id:int, data:BillStatusIn, db:Session=Depends(get_db), user:User=Depends(current_user)):
    bill=owned_or_404(db,Bill,bill_id,user)
    previous_status=bill.status
    bill.status=data.status
    sync_bill_cashflow(db,user,bill,previous_status)
    audit(db,user,"bill.status_changed","bill",bill.id)
    db.commit(); db.refresh(bill)
    return bill
@app.delete("/bills/{bill_id}")
def delete_bill(bill_id:int, db:Session=Depends(get_db), user:User=Depends(current_user)):
    bill=owned_or_404(db,Bill,bill_id,user); linked=db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id==user.id,CashFlowTransaction.source==f"bill:{bill.id}").first(); audit(db,user,"bill.deleted","bill",bill.id); db.delete(bill);
    if linked: db.delete(linked)
    db.commit(); return {"ok":True}

@app.get("/subscriptions", response_model=list[SubscriptionOut])
def list_subscriptions(db:Session=Depends(get_db), user:User=Depends(current_user)):
    return db.query(Subscription).filter(Subscription.owner_id==user.id).order_by(Subscription.renewal_date.asc()).all()
@app.post("/subscriptions", response_model=SubscriptionOut)
def create_subscription(data:SubscriptionIn, db:Session=Depends(get_db), user:User=Depends(current_user)):
    item=Subscription(**data.model_dump(), owner_id=user.id); db.add(item); db.flush(); audit(db,user,"subscription.created","subscription",item.id); db.commit(); db.refresh(item); return item
@app.patch("/subscriptions/{item_id}", response_model=SubscriptionOut)
def update_subscription(item_id:int,data:SubscriptionIn,db:Session=Depends(get_db),user:User=Depends(current_user)):
    item=owned_or_404(db,Subscription,item_id,user)
    for k,v in data.model_dump().items(): setattr(item,k,v)
    audit(db,user,"subscription.updated","subscription",item.id); db.commit(); db.refresh(item); return item
@app.post("/subscriptions/{item_id}/mark-paid", response_model=SubscriptionOut)
def mark_subscription_paid(item_id:int, data:SubscriptionPaymentIn, db:Session=Depends(get_db), user:User=Depends(current_user)):
    item=owned_or_404(db,Subscription,item_id,user)
    period=item.renewal_date or date.today()
    if data.period_date != period:
        raise HTTPException(409,"The renewal date changed. Refresh the subscriptions list before recording this payment.")
    source_key=f"sub:{item.id}:{period.isoformat()}"
    existing=db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id==user.id,CashFlowTransaction.source==source_key).first()
    if existing: raise HTTPException(409,"This renewal has already been recorded as paid")
    db.add(CashFlowTransaction(owner_id=user.id,title=f"Subscription renewal: {item.name}",kind="expense",category="Subscriptions",amount=item.amount,transaction_date=date.today(),note=f"Renewal payment confirmed for {period.isoformat()}.",source=source_key))
    item.renewal_date=advance_renewal_date(period,item.cycle)
    audit(db,user,"subscription.renewal_paid","subscription",item.id)
    db.commit(); db.refresh(item)
    return item

@app.post("/subscriptions/{item_id}/undo-payment", response_model=SubscriptionOut)
def undo_subscription_payment(item_id:int, db:Session=Depends(get_db), user:User=Depends(current_user)):
    item=owned_or_404(db,Subscription,item_id,user)
    prefix=f"sub:{item.id}:"
    transaction=db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id==user.id,CashFlowTransaction.source.like(f"{prefix}%")).order_by(CashFlowTransaction.id.desc()).first()
    if not transaction: raise HTTPException(404,"No recorded renewal payment was found")
    try: previous_date=date.fromisoformat(transaction.source[len(prefix):])
    except ValueError: raise HTTPException(409,"The linked renewal record is invalid")
    item.renewal_date=previous_date
    db.delete(transaction)
    audit(db,user,"subscription.renewal_payment_undone","subscription",item.id)
    db.commit(); db.refresh(item)
    return item

@app.delete("/subscriptions/{item_id}")
def delete_subscription(item_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    item=owned_or_404(db,Subscription,item_id,user); audit(db,user,"subscription.deleted","subscription",item.id); db.delete(item); db.commit(); return {"ok":True}

@app.get("/dashboard")
def dashboard(db:Session=Depends(get_db),user:User=Depends(current_user)):
    bills=db.query(Bill).filter(Bill.owner_id==user.id).all(); subs=db.query(Subscription).filter(Subscription.owner_id==user.id,Subscription.status=="Active").all()
    pending=[b for b in bills if b.status.lower() not in ("paid","completed")]; upcoming=[b for b in pending if b.due_date and b.due_date>=date.today()]; overdue=[b for b in pending if b.due_date and b.due_date<date.today()]
    paid=[b for b in bills if b.status.lower() in ("paid","completed")]
    return {"pending_total":round(sum(b.amount for b in pending),2),"upcoming_total":round(sum(b.amount for b in upcoming),2),"overdue_total":round(sum(b.amount for b in overdue),2),"paid_total":round(sum(b.amount for b in paid),2),"paid_count":len(paid),"active_subscriptions":len(subs),"monthly_subscription_total":round(sum(s.amount*(12 if s.cycle.lower()=="yearly" else 52 if s.cycle.lower()=="weekly" else 1)/12 for s in subs),2),"pending_count":len(pending),"overdue_count":len(overdue)}

@app.get("/insights")
def insights(db:Session=Depends(get_db),user:User=Depends(current_user)):
    subs=db.query(Subscription).filter(Subscription.owner_id==user.id,Subscription.status=="Active").all(); results=[]
    for s in subs:
        if s.previous_amount and s.previous_amount>0 and s.amount>s.previous_amount:
            delta=s.amount-s.previous_amount; results.append({"type":"price_hike","severity":"warning","title":f"{s.name} price increased","description":f"Recurring price rose by ₹{delta:.2f} ({delta/s.previous_amount*100:.0f}%). Review whether this plan still fits your needs.","potential_saving":round(delta*12,2)})
    grouped={}
    for s in subs: grouped.setdefault(s.name.casefold().strip(),[]).append(s)
    for group in grouped.values():
        if len(group)>1: results.append({"type":"duplicate","severity":"danger","title":f"Possible duplicate: {group[0].name}","description":"Multiple active records share this service name. Confirm whether both are intentional.","potential_saving":round(sum(x.amount for x in group[1:])*12,2)})
    if not results: results.append({"type":"tip","severity":"success","title":"No subscription alerts found","description":"Add subscription history and renewal details to enable more comparisons. This is based on your current records.","potential_saving":0})
    return results

@app.post("/uploads")
async def upload_file(file:UploadFile=File(...),db:Session=Depends(get_db),user:User=Depends(current_user)):
    allowed={".pdf",".txt",".csv"}; ext=Path(file.filename or "").suffix.lower()
    if ext not in allowed: raise HTTPException(415,"For bill extraction, upload a text-based PDF, TXT or CSV file. Scanned-image OCR is not enabled.")
    max_bytes=int(os.getenv("MAX_UPLOAD_MB","10"))*1024*1024; content=await file.read(max_bytes+1)
    if len(content)>max_bytes: raise HTTPException(413,"File is larger than the upload limit")
    extracted=""
    if ext==".pdf":
        try: extracted="\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(content)).pages)[:50000]
        except Exception: raise HTTPException(400,"This PDF could not be read. Please try another PDF.")
    else:
        try: extracted=content.decode("utf-8-sig")[:50000]
        except UnicodeDecodeError: raise HTTPException(400,"This file is not valid UTF-8 text. Please upload a readable CSV or TXT file.")
    upload_dir=Path(os.getenv("UPLOAD_DIR","./uploads")); upload_dir.mkdir(parents=True,exist_ok=True); stored=f"{user.id}_{uuid.uuid4().hex}{ext}"; (upload_dir/stored).write_bytes(content)
    fields=guess_bill_fields(extracted,file.filename or stored)
    status="Ready to review" if extracted.strip() else "Needs manual entry"
    record=Upload(owner_id=user.id,original_name=Path(file.filename or stored).name[:255],stored_name=stored,content_type=file.content_type or "",size_bytes=len(content),extracted_text=extracted,review_status=status)
    db.add(record); db.flush(); audit(db,user,"document.uploaded","upload",record.id); db.commit(); db.refresh(record)
    return {"id":record.id,"filename":record.original_name,"size_bytes":record.size_bytes,"review_status":record.review_status,"extracted_text_preview":extracted[:500],"suggested_bill":fields}
@app.get("/uploads")
def list_uploads(db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=db.query(Upload).filter(Upload.owner_id==user.id).order_by(Upload.uploaded_at.desc()).all()
    return [{"id":x.id,"filename":x.original_name,"size_bytes":x.size_bytes,"review_status":x.review_status,"uploaded_at":x.uploaded_at.isoformat()} for x in rows]

@app.get("/uploads/{upload_id}")
def get_upload_for_review(upload_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    upload=owned_or_404(db,Upload,upload_id,user)
    return {"id":upload.id,"filename":upload.original_name,"size_bytes":upload.size_bytes,"review_status":upload.review_status,"suggested_bill":guess_bill_fields(upload.extracted_text,upload.original_name)}
@app.post("/uploads/{upload_id}/create-bill",response_model=BillOut)
def create_bill_from_upload(upload_id:int,data:BillIn,db:Session=Depends(get_db),user:User=Depends(current_user)):
    upload=owned_or_404(db,Upload,upload_id,user)
    if upload.review_status=="Bill created": raise HTTPException(409,"A bill has already been created from this upload")
    bill=Bill(**data.model_dump(),owner_id=user.id); db.add(bill); upload.review_status="Bill created"; db.flush(); sync_bill_cashflow(db,user,bill); audit(db,user,"bill.created_from_upload","bill",bill.id); db.commit(); db.refresh(bill); return bill

@app.get("/cashflow/transactions",response_model=list[TransactionOut])
def cashflow_transactions(db:Session=Depends(get_db),user:User=Depends(current_user)):
    return db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id==user.id).order_by(CashFlowTransaction.transaction_date.desc(),CashFlowTransaction.id.desc()).all()
@app.post("/cashflow/transactions",response_model=TransactionOut)
def add_transaction(data:TransactionIn,db:Session=Depends(get_db),user:User=Depends(current_user)):
    if data.kind not in ("income","expense"): raise HTTPException(422,"kind must be income or expense")
    row=CashFlowTransaction(**data.model_dump(),owner_id=user.id); db.add(row); db.flush(); audit(db,user,"cashflow.transaction.created","transaction",row.id); db.commit(); db.refresh(row); return row
@app.delete("/cashflow/transactions/{transaction_id}")
def delete_transaction(transaction_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    row=owned_or_404(db,CashFlowTransaction,transaction_id,user)
    if row.source.startswith(("bill:", "sub:", "recovery:")): raise HTTPException(409,"This transaction is linked to a confirmed bill, subscription payment or received recovery. Undo the status from its related record instead.")
    audit(db,user,"cashflow.transaction.deleted","transaction",row.id); db.delete(row); db.commit(); return {"ok":True}
@app.get("/cashflow/summary")
def cashflow_summary(db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id==user.id).all(); months=[]
    today=date.today()
    for offset in range(5,-1,-1):
        month=today.month-offset; year=today.year
        while month<=0: month+=12; year-=1
        inc=sum(x.amount for x in rows if x.kind=="income" and x.transaction_date.year==year and x.transaction_date.month==month)
        exp=sum(x.amount for x in rows if x.kind=="expense" and x.transaction_date.year==year and x.transaction_date.month==month)
        months.append({"month":f"{year}-{month:02d}","income":round(inc,2),"expenses":round(exp,2),"net":round(inc-exp,2)})
    income=sum(x.amount for x in rows if x.kind=="income"); expenses=sum(x.amount for x in rows if x.kind=="expense")
    return {"total_income":round(income,2),"total_expenses":round(expenses,2),"net_cash_flow":round(income-expenses,2),"savings_rate":round((income-expenses)/income*100,1) if income else None,"months":months}
@app.get("/audit-logs")
def audit_logs(db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=db.query(AuditLog).filter(AuditLog.owner_id==user.id).order_by(AuditLog.created_at.desc()).limit(100).all()
    return [{"action":x.action,"entity_type":x.entity_type,"entity_id":x.entity_id,"created_at":x.created_at.isoformat()} for x in rows]


@app.get("/recoveries", response_model=list[RecoveryOut])
def list_recoveries(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(RecoveryItem).filter(RecoveryItem.owner_id == user.id).order_by(RecoveryItem.created_at.desc()).all()


@app.post("/recoveries", response_model=RecoveryOut)
def create_recovery(data: RecoveryIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = RecoveryItem(**data.model_dump(), owner_id=user.id)
    if row.status == "Received":
        row.received_date = date.today()
    db.add(row); db.flush(); sync_recovery_cashflow(db, user, row); audit(db, user, "recovery.created", "recovery", row.id)
    db.commit(); db.refresh(row)
    return row


@app.patch("/recoveries/{item_id}", response_model=RecoveryOut)
def update_recovery(item_id: int, data: RecoveryIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = owned_or_404(db, RecoveryItem, item_id, user)
    previous_status = row.status
    for key, value in data.model_dump().items():
        setattr(row, key, value)
    if row.status == "Received" and previous_status != "Received":
        row.received_date = date.today()
    elif row.status != "Received":
        row.received_date = None
    sync_recovery_cashflow(db, user, row)
    audit(db, user, "recovery.updated", "recovery", row.id)
    db.commit(); db.refresh(row)
    return row


@app.patch("/recoveries/{item_id}/status", response_model=RecoveryOut)
def update_recovery_status(item_id: int, data: RecoveryStatusIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = owned_or_404(db, RecoveryItem, item_id, user)
    row.status = data.status
    row.received_date = date.today() if data.status == "Received" else None
    sync_recovery_cashflow(db, user, row)
    audit(db, user, "recovery.status_changed", "recovery", row.id)
    db.commit(); db.refresh(row)
    return row


@app.delete("/recoveries/{item_id}")
def delete_recovery(item_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = owned_or_404(db, RecoveryItem, item_id, user)
    linked = db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id == user.id, CashFlowTransaction.source == f"recovery:{row.id}").first()
    audit(db, user, "recovery.deleted", "recovery", row.id)
    if linked: db.delete(linked)
    db.delete(row); db.commit()
    return {"ok": True}


@app.get("/approvals", response_model=list[ApprovalOut])
def list_approvals(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(ApprovalRequest).filter(ApprovalRequest.owner_id == user.id).order_by(ApprovalRequest.created_at.desc()).all()


@app.post("/approvals", response_model=ApprovalOut)
def create_approval(data: ApprovalIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = ApprovalRequest(**data.model_dump(), owner_id=user.id)
    db.add(row); db.flush(); audit(db, user, "approval.created", "approval", row.id)
    db.commit(); db.refresh(row)
    return row


@app.patch("/approvals/{item_id}/decision", response_model=ApprovalOut)
def decide_approval(item_id: int, data: ApprovalDecisionIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = owned_or_404(db, ApprovalRequest, item_id, user)
    if row.status != "Pending":
        raise HTTPException(409, "This approval request has already been decided")
    row.status = data.status
    row.decision_note = data.decision_note
    row.decided_at = datetime.utcnow()
    audit(db, user, f"approval.{data.status.lower()}", "approval", row.id)
    db.commit(); db.refresh(row)
    return row
