from datetime import date, datetime
from pydantic import BaseModel, EmailStr, ConfigDict

class RegisterIn(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)

class BillIn(BaseModel):
    title: str
    provider: str = ""
    amount: float
    due_date: date | None = None
    status: str = "Pending"
    category: str = "Other"
    note: str = ""

class BillOut(BillIn):
    id: int
    model_config = ConfigDict(from_attributes=True)

class SubscriptionIn(BaseModel):
    name: str
    amount: float
    cycle: str = "Monthly"
    renewal_date: date | None = None
    previous_amount: float | None = None
    status: str = "Active"

class SubscriptionOut(SubscriptionIn):
    id: int
    model_config = ConfigDict(from_attributes=True)
