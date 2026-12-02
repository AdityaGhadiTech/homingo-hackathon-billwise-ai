"""Tool-calling financial assistant for BillWise AI.
Uses any OpenAI-compatible chat-completions endpoint (OpenAI, Ollama, etc.).
All exposed tools are read-only; financial actions require a separate user confirmation.
"""
import json, os
from datetime import date
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from sqlalchemy.orm import Session
from .models import Bill, Subscription, CashFlowTransaction

TOOLS = [
 {"type":"function","function":{"name":"list_bills","description":"List this user's bills with amount, due date and status.","parameters":{"type":"object","properties":{"status":{"type":"string","enum":["all","pending","paid","overdue"],"default":"all"}},"required":[]}}},
 {"type":"function","function":{"name":"list_subscriptions","description":"List this user's subscriptions, renewal dates and prices.","parameters":{"type":"object","properties":{},"required":[]}}},
 {"type":"function","function":{"name":"cash_flow_summary","description":"Summarize income, expenses and net cash flow for this user.","parameters":{"type":"object","properties":{},"required":[]}}},
 {"type":"function","function":{"name":"find_savings_opportunities","description":"Find subscription price hikes, possible duplicate subscription names and upcoming bill deadlines.","parameters":{"type":"object","properties":{},"required":[]}}}
]

SYSTEM = """You are BillWise AI, a careful personal financial chief-of-staff. You can inspect only the authenticated user's BillWise records using tools. Use tools before answering questions about their records. Explain findings clearly and use INR. Never invent records or claim an action was completed. Your tools are read-only: you cannot pay bills, cancel subscriptions, send emails, contact providers, or move money. If the user asks for such an action, explain the next step and say it requires explicit approval and an available integration. Protect privacy; never reveal another user's data. Be concise and practical."""

def _run_tool(name, args, db: Session, user):
    if name == "list_bills":
        q = db.query(Bill).filter(Bill.owner_id == user.id)
        status = (args or {}).get("status", "all")
        if status == "pending": q = q.filter(Bill.status.notin_(["Paid", "Completed"]))
        elif status == "paid": q = q.filter(Bill.status.in_(["Paid", "Completed"]))
        elif status == "overdue": q = q.filter(Bill.status == "Overdue")
        rows = q.order_by(Bill.due_date.asc()).limit(100).all()
        return [{"id":x.id,"title":x.title,"provider":x.provider,"amount":x.amount,"due_date":str(x.due_date) if x.due_date else None,"status":x.status,"category":x.category} for x in rows]
    if name == "list_subscriptions":
        rows = db.query(Subscription).filter(Subscription.owner_id == user.id).order_by(Subscription.renewal_date.asc()).limit(100).all()
        return [{"id":x.id,"name":x.name,"amount":x.amount,"cycle":x.cycle,"renewal_date":str(x.renewal_date) if x.renewal_date else None,"previous_amount":x.previous_amount,"status":x.status} for x in rows]
    if name == "cash_flow_summary":
        rows = db.query(CashFlowTransaction).filter(CashFlowTransaction.owner_id == user.id).all()
        income = sum(float(x.amount) for x in rows if x.kind == "income")
        expenses = sum(float(x.amount) for x in rows if x.kind == "expense")
        return {"transaction_count":len(rows),"total_income":round(income,2),"total_expenses":round(expenses,2),"net_cash_flow":round(income-expenses,2),"currency":"INR"}
    if name == "find_savings_opportunities":
        subs = db.query(Subscription).filter(Subscription.owner_id == user.id, Subscription.status == "Active").all()
        bills = db.query(Bill).filter(Bill.owner_id == user.id).all()
        hikes=[]
        for s in subs:
            if s.previous_amount is not None and float(s.amount) > float(s.previous_amount):
                hikes.append({"subscription":s.name,"previous_amount":s.previous_amount,"current_amount":s.amount,"increase":round(s.amount-s.previous_amount,2),"increase_percent":round((s.amount-s.previous_amount)/s.previous_amount*100,1) if s.previous_amount else None})
        groups={}
        for s in subs: groups.setdefault(' '.join(s.name.lower().split()),[]).append(s)
        duplicates=[{"normalized_name":k,"subscription_ids":[x.id for x in v],"names":[x.name for x in v]} for k,v in groups.items() if len(v)>1]
        today=date.today()
        upcoming=[{"title":b.title,"amount":b.amount,"due_date":str(b.due_date)} for b in bills if b.due_date and b.due_date>=today and b.status not in ("Paid","Completed")]
        return {"price_hikes":hikes,"possible_exact_name_duplicates":duplicates,"upcoming_unpaid_bills":sorted(upcoming,key=lambda x:x['due_date'])[:20]}
    return {"error":"Tool not available"}

def chat_with_agent(messages, db: Session, user, language='auto'):
    api_key=os.getenv("OPENAI_API_KEY", "")
    base=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key and "localhost" not in base and "127.0.0.1" not in base:
        raise RuntimeError("AI provider is not configured. Set OPENAI_API_KEY, or configure OPENAI_BASE_URL for a local Ollama server.")
    # The language of the latest user message is authoritative. The UI language
    # is only a fallback when the message itself is too short or ambiguous.
    language_instructions = {
        "en": "Reply in the language used in the latest user message. If that message is English, reply in natural English. If it is Hindi, Marathi, or Hinglish, use that language instead. Do not let the UI language override the user's message.",
        "hi": "Reply in the language used in the latest user message. Use natural Hindi in Devanagari when the user writes Hindi in Devanagari; use Roman Hinglish when the user writes Hindi/Hinglish in Roman letters. Use Marathi or English if the latest message is in those languages. The UI language is only a fallback.",
        "mr": "Reply in the language used in the latest user message. Use natural Marathi in Devanagari when the user writes Marathi in Devanagari; mirror Roman Marathi if they use Roman Marathi. Use Hindi, Hinglish, or English when that is the language of the latest message. The UI language is only a fallback.",
        "hinglish": "Reply in the language and script used in the latest user message. When the user writes Hinglish/Roman Hindi, reply in natural Hinglish using Roman letters and natural English mixing. Do not switch to Devanagari Hindi unless the user uses or requests it. Use English, Hindi, or Marathi if that is what the latest message uses. The UI language is only a fallback.",
        "auto": "Identify the language and script of the latest user message and reply in that same language and script. Support English, Hindi, Marathi, and Hinglish. For Roman Hindi/Hinglish, reply in Roman Hinglish; for Devanagari Hindi, reply in Devanagari Hindi; for Marathi, reply in Marathi. If the message mixes languages, mirror the mix naturally. Never default to English merely because the UI is in English."
    }
    language_rule = language_instructions.get(language, language_instructions["auto"])
    latest_user_text = next(
        (m.get("content", "") for m in reversed(messages) if m.get("role") == "user"),
        ""
    )
    response_language_rule = (
        "MANDATORY RESPONSE LANGUAGE RULE: The language and writing style of the "
        "LATEST USER MESSAGE determine the language of your entire reply. "
        "The selected interface language is not the response language and must "
        "never override the latest user's language. Detect the latest message "
        "from its wording and script. Reply in English for English, Hindi for "
        "Hindi, Marathi for Marathi, and conversational Roman Hinglish for "
        "Hinglish/Roman Hindi. If the user switches language mid-conversation, "
        "switch immediately in the very next response. Keep this rule after "
        "every tool call. Never explain that you are switching languages."
    )
    conversation=[{
        "role":"system",
        "content": SYSTEM + "\n\n" + response_language_rule +
                  "\n\nUI LANGUAGE FALLBACK ONLY: " + language_rule +
                  "\n\nLATEST USER MESSAGE (use this to determine response language): " +
                  json.dumps(latest_user_text, ensure_ascii=False)
    }]
    for m in messages[-12:]:
        role=m.get("role")
        content=m.get("content")
        if role in ("user","assistant") and isinstance(content,str): conversation.append({"role":role,"content":content[:6000]})
    used_tools=[]
    for _ in range(5):
        payload={"model":model,"messages":conversation,"tools":TOOLS,"tool_choice":"auto","temperature":0.2}
        headers={"Content-Type":"application/json"}
        if api_key: headers["Authorization"]="Bearer "+api_key
        req=Request(base+"/chat/completions",data=json.dumps(payload).encode(),headers=headers,method="POST")
        try:
            with urlopen(req,timeout=45) as response: result=json.loads(response.read().decode())
        except HTTPError as e:
            detail = e.read().decode(errors="replace")
            print("AI PROVIDER ERROR:", e.code, detail, flush=True)
            raise RuntimeError(f"AI provider returned HTTP {e.code}: {detail}")
        except (URLError, TimeoutError) as e:
            raise RuntimeError(f"Could not reach AI provider: {e}")
        choice=result.get("choices",[{}])[0].get("message",{})
        calls=choice.get("tool_calls") or []
        if not calls:
            return {"reply":choice.get("content") or "I couldn't form a response. Please try again.","agent":"BillWise Financial Chief of Staff","model":model,"tools_used":used_tools}
        conversation.append(choice)
        used=[]
        for call in calls:
            fn=call.get("function",{}); name=fn.get("name")
            try: args=json.loads(fn.get("arguments") or "{}")
            except json.JSONDecodeError: args={}
            output=_run_tool(name,args,db,user)
            used_tools.append(name)
            conversation.append({"role":"tool","tool_call_id":call.get("id"),"content":json.dumps(output,default=str)[:12000]})
    raise RuntimeError("The agent reached its tool-step limit. Please narrow the request and try again.")
