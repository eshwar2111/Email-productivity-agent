"""
Pydantic Models for Email API
Location: backend/models/email_model.py
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class EmailBase(BaseModel):
    sender: str
    subject: str
    body: str
    category: Optional[str] = "Uncategorized"


class EmailCreate(EmailBase):
    gmail_id: str
    thread_id: str
    date: Optional[datetime] = None


class EmailUpdate(BaseModel):
    category: Optional[str] = None
    is_read: Optional[bool] = None


class EmailResponse(EmailBase):
    id: str
    gmail_id: str
    thread_id: str
    date: datetime
    category: str
    is_processed: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EmailWithDetails(EmailResponse):
    action_items: List['ActionItemResponse'] = []
    drafts: List['DraftResponse'] = []


class ActionItemResponse(BaseModel):
    id: int
    task: str
    deadline: Optional[datetime] = None
    priority: str
    is_completed: bool
    
    class Config:
        from_attributes = True


class DraftResponse(BaseModel):
    id: int
    to_address: str
    subject: str
    body: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True
