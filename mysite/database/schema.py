from pydantic import BaseModel, EmailStr
from typing import Optional, List
from .models import SwapStatusChoices
from datetime import date, datetime

class UserProfileInputSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    password: str
    age: Optional[int]
    phone_number: Optional[str]

class UserProfileOutSchema(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    age: Optional[int]
    phone_number: Optional[str]
    time_balance: int
    data_register: date

class UserLoginSchema(BaseModel):
    username: str
    password: str

class SkillCategoryInputSchema(BaseModel):
    category_name: str

class SkillCategoryOutSchema(BaseModel):
    id: int
    category_name: str

class SkillInputSchema(BaseModel):
    category_id: int
    skill_name: str
    description: str
    is_offering: bool

class SkillOutSchema(BaseModel):
    id: int
    category_id: int
    owner_id: int
    skill_name: str
    description: str
    is_offering: bool
    created_date: date

class SwapTransactionInputSchema(BaseModel):
    provider_id: int
    skill_id: int
    hours_duration: int = 1

class SwapTransactionOutSchema(BaseModel):
    id: int
    provider_id: int
    receiver_id: int
    skill_id: int
    hours_duration: int
    status: SwapStatusChoices
    created_at: datetime
    updated_at: datetime