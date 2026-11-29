import os, uuid
from pathlib import Path
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pypdf import PdfReader
from .database import Base, engine, get_db
from .models import User, Bill, Subscription, Upload
from .schemas import RegisterIn, LoginIn, UserOut, BillIn, BillOut, SubscriptionIn, SubscriptionOut
from .security import hash_password, verify_password, create_token, current_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="BillWise AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"service": "BillWise AI API", "status": "ok", "docs": "/docs", "health": "/health"}

@app.get("/health")
def health():
    return {"status": "ok", "service": "BillWise AI"}

@app.post("/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if len(data.password) < 8:
        raise HTTPException(400, "Password must contain at least 8 characters")
    if db.query(User).filter(User.email == data.email.lower()).first():
        raise HTTPException(409, "An account with this email already exists")
    user = User(name=data.name.strip(), email=data.email.lower(), password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_token(user.id), "token_type": "bearer", "user": UserOut.model_validate(user)}

@app.post("/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer", "user": UserOut.model_validate(user)}

@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user

@app.get("/bills", response_model=list[BillOut])
def list_bills(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Bill).filter(Bill.owner_id == user.id).order_by(Bill.due_date.asc()).all()

@app.post("/bills", response_model=BillOut)
def create_bill(data: BillIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    bill = Bill(**data.model_dump(), owner_id=user.id)
    db.add(bill); db.commit(); db.refresh(bill); return bill

@app.get("/subscriptions", response_model=list[SubscriptionOut])
def list_subscriptions(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Subscription).filter(Subscription.owner_id == user.id).all()

@app.post("/subscriptions", response_model=SubscriptionOut)
def create_subscription(data: SubscriptionIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = Subscription(**data.model_dump(), owner_id=user.id)
    db.add(item); db.commit(); db.refresh(item); return item

@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(current_user)):
    bills = db.query(Bill).filter(Bill.owner_id == user.id).all()
    subs = db.query(Subscription).filter(Subscription.owner_id == user.id, Subscription.status == "Active").all()
    pending = [b for b in bills if b.status.lower() not in ("paid", "completed")]
    upcoming = [b for b in pending if b.due_date and b.due_date >= date.today()]
    overdue = [b for b in pending if b.due_date and b.due_date < date.today()]
    return {"pending_total": round(sum(b.amount for b in pending), 2), "upcoming_total": round(sum(b.amount for b in upcoming), 2), "overdue_total": round(sum(b.amount for b in overdue), 2), "active_subscriptions": len(subs), "monthly_subscription_total": round(sum(s.amount * (12 if s.cycle.lower()=="yearly" else 1) / 12 for s in subs), 2), "pending_count": len(pending), "overdue_count": len(overdue)}

@app.get("/insights")
def insights(db: Session = Depends(get_db), user: User = Depends(current_user)):
    subs = db.query(Subscription).filter(Subscription.owner_id == user.id, Subscription.status == "Active").all()
    bills = db.query(Bill).filter(Bill.owner_id == user.id).all()
    results = []
    for s in subs:
        if s.previous_amount and s.amount > s.previous_amount:
            delta = s.amount - s.previous_amount
            results.append({"type":"price_hike","severity":"warning","title":f"{s.name} price increased","description":f"Your recurring price rose by ₹{delta:.2f} ({(delta/s.previous_amount)*100:.0f}%). Review whether the plan still fits your needs.","potential_saving":round(delta*12,2)})
    names = {}
    for s in subs:
        key = s.name.lower().strip()
        names.setdefault(key, []).append(s)
    for name, group in names.items():
        if len(group) > 1:
            results.append({"type":"duplicate","severity":"danger","title":f"Possible duplicate: {group[0].name}","description":"More than one active record has the same service name. Check whether both are intentional.","potential_saving":round(sum(x.amount for x in group[1:])*12,2)})
    if not results:
        results.append({"type":"tip","severity":"success","title":"Your subscriptions look organized","description":"Add previous prices and renewal dates to unlock more useful savings checks.","potential_saving":0})
    return results

@app.post("/uploads")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(current_user)):
    allowed = {".pdf", ".txt", ".csv", ".png", ".jpg", ".jpeg", ".webp"}
    ext = Path(file.filename or "").suffix.lower()
    if ext not in allowed:
        raise HTTPException(415, "Upload a PDF, TXT, CSV or image file")
    max_bytes = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(413, "File is larger than the upload limit")
    upload_dir = Path(os.getenv("UPLOAD_DIR", "./uploads")); upload_dir.mkdir(parents=True, exist_ok=True)
    stored = f"{user.id}_{uuid.uuid4().hex}{ext}"
    (upload_dir / stored).write_bytes(content)
    extracted = ""
    if ext == ".pdf":
        try:
            import io
            reader = PdfReader(io.BytesIO(content))
            extracted = "\n".join((p.extract_text() or "") for p in reader.pages)[:30000]
        except Exception:
            extracted = ""
    elif ext in (".txt", ".csv"):
        extracted = content.decode("utf-8", errors="ignore")[:30000]
    record = Upload(owner_id=user.id, original_name=file.filename or stored, stored_name=stored, content_type=file.content_type or "", size_bytes=len(content), extracted_text=extracted, review_status="Ready to review" if extracted else "Needs review")
    db.add(record); db.commit(); db.refresh(record)
    return {"id": record.id, "filename": record.original_name, "size_bytes": record.size_bytes, "review_status": record.review_status, "extracted_text_preview": extracted[:500]}

@app.get("/uploads")
def list_uploads(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(Upload).filter(Upload.owner_id == user.id).order_by(Upload.uploaded_at.desc()).all()
    return [{"id":x.id,"filename":x.original_name,"size_bytes":x.size_bytes,"review_status":x.review_status,"uploaded_at":x.uploaded_at.isoformat()} for x in rows]
