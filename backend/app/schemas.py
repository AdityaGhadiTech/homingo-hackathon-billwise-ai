from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, ConfigDict, Field


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


class BillIn(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    provider: str = Field(default="", max_length=180)
    amount: float = Field(gt=0, allow_inf_nan=False)
    due_date: date | None = None
    status: Literal["Pending", "Paid", "Overdue"] = "Pending"
    category: str = Field(default="Other", max_length=80)
    note: str = Field(default="", max_length=2000)


class BillOut(BillIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


class BillStatusIn(BaseModel):
    status: Literal["Pending", "Paid", "Overdue"]


class SubscriptionIn(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    amount: float = Field(gt=0, allow_inf_nan=False)
    cycle: Literal["Weekly", "Monthly", "Quarterly", "Yearly"] = "Monthly"
    renewal_date: date | None = None
    previous_amount: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    status: Literal["Active", "Paused", "Cancelled"] = "Active"


class SubscriptionOut(SubscriptionIn):
    id: int
    model_config = ConfigDict(from_attributes=True)


class TransactionIn(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    kind: Literal["income", "expense"]
    category: str = Field(default="Other", max_length=80)
    amount: float = Field(gt=0, allow_inf_nan=False)
    transaction_date: date = Field(default_factory=date.today)
    note: str = Field(default="", max_length=1000)


class TransactionOut(TransactionIn):
    id: int
    source: str
    model_config = ConfigDict(from_attributes=True)


class SubscriptionPaymentIn(BaseModel):
    period_date: date


class RecoveryIn(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    kind: Literal["Refund", "Cashback", "Deposit", "Reimbursement", "Overpayment", "Other"] = "Refund"
    amount: float = Field(gt=0, allow_inf_nan=False)
    expected_date: date | None = None
    status: Literal["Pending", "Received", "Cancelled"] = "Pending"
    note: str = Field(default="", max_length=2000)


class RecoveryStatusIn(BaseModel):
    status: Literal["Pending", "Received", "Cancelled"]


class RecoveryOut(RecoveryIn):
    id: int
    received_date: date | None = None
    model_config = ConfigDict(from_attributes=True)


class ApprovalIn(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    description: str = Field(default="", max_length=2000)
    action_type: Literal["Payment", "Subscription change", "Bill action", "Data action", "General"] = "General"
    amount: float | None = Field(default=None, gt=0, allow_inf_nan=False)


class ApprovalDecisionIn(BaseModel):
    status: Literal["Approved", "Rejected"]
    decision_note: str = Field(default="", max_length=2000)


class ApprovalOut(BaseModel):
    id: int
    title: str
    description: str
    action_type: str
    amount: float | None
    status: str
    decision_note: str
    created_at: datetime
    decided_at: datetime | None
    model_config = ConfigDict(from_attributes=True)
