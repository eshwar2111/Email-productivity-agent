"""
Pydantic Models for Prompt API
Location: backend/models/prompt_model.py
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PromptBase(BaseModel):
    name: str
    prompt_type: str  # categorization, action_item, reply, summary
    content: str
    description: Optional[str] = None


class PromptCreate(PromptBase):
    is_default: bool = False


class PromptUpdate(BaseModel):
    content: Optional[str] = None
    description: Optional[str] = None


class PromptResponse(PromptBase):
    id: int
    is_default: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PromptInUse(BaseModel):
    id: int
    name: str
    prompt_type: str
    content: str
