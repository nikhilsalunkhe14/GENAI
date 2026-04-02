"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


class UserRegister(BaseModel):
    """User registration schema."""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., min_length=8, description="Password (min 8 chars)")


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    """User response schema."""
    id: str = Field(alias="_id")
    email: EmailStr
    created_at: datetime
    
    model_config = {"populate_by_name": True}


class StoryCreate(BaseModel):
    """Story creation schema."""
    raw_text: str = Field(..., min_length=10, description="Raw impact story text")
    region: Optional[str] = Field(None, description="Geographic region")
    length: Optional[str] = Field("200", pattern="^(50|200|500)$", description="Narrative length: 50, 200, or 500 words")
    consent: bool = Field(True, description="Participant consent for data usage")


class StoryReview(BaseModel):
    """Story review schema."""
    status: str = Field(..., pattern="^(pending|approved|rejected)$", description="Review status")


class StoryResponse(BaseModel):
    """Story response schema."""
    id: str = Field(alias="_id")
    raw_text: str
    masked_text: str
    generated_narrative: str
    region: Optional[str]
    status: str
    created_at: datetime
    user_id: str
    
    model_config = {"populate_by_name": True}


class ErrorResponse(BaseModel):
    """Standardized error response."""
    error_code: str
    message: str
    details: dict = Field(default_factory=dict)