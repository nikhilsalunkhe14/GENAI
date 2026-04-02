from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str
    email: EmailStr
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class StoryCreate(BaseModel):
    raw_text: str
    region: Optional[str] = None

class Story(BaseModel):
    id: str
    raw_text: str
    masked_text: str
    generated_narrative: str
    region: Optional[str] = None
    status: str = "pending"  # pending, reviewed, approved
    created_at: datetime
    user_id: str