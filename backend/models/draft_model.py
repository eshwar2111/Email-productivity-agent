"""
Pydantic Models for Draft API
Location: backend/models/draft_model.py
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class DraftBase(BaseModel):
    to_address: str
    subject: str
    body: str
    tone: str = "professional"


class DraftCreate(DraftBase):
    email_id: Optional[str] = None


class DraftUpdate(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    tone: Optional[str] = None


class DraftResponse(DraftBase):
    id: int
    email_id: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    suggested_follow_ups: Optional[List[str]] = None
    
    class Config:
        from_attributes = True


class DraftWithEmail(DraftResponse):
    email_subject: Optional[str] = None
    email_sender: Optional[str] = None
