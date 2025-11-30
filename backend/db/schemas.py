"""
Database Models (SQLAlchemy ORM)
Location: backend/db/schemas.py
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Email(Base):
    """
    Email table - stores Gmail emails
    """
    __tablename__ = "emails"
    
    id = Column(String, primary_key=True, index=True)
    gmail_id = Column(String, unique=True, index=True)
    thread_id = Column(String, index=True)
    sender = Column(String, index=True)
    subject = Column(String, index=True)
    body = Column(Text)
    date = Column(DateTime, index=True)
    category = Column(String, default="Uncategorized")  # Important, Newsletter, Spam, To-Do
    is_read = Column(Boolean, default=False)
    is_processed = Column(Boolean, default=False)
    
    # Relationships
    action_items = relationship("ActionItem", back_populates="email", cascade="all, delete-orphan")
    drafts = relationship("Draft", back_populates="email", cascade="all, delete-orphan")
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Email(id={self.id}, sender={self.sender}, subject={self.subject})>"


class ActionItem(Base):
    """
    Action Items table - extracted tasks from emails
    """
    __tablename__ = "action_items"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(String, ForeignKey("emails.id"))
    task = Column(String, index=True)
    deadline = Column(DateTime, nullable=True)
    priority = Column(String, default="medium")  # low, medium, high
    is_completed = Column(Boolean, default=False)
    
    # Relationship
    email = relationship("Email", back_populates="action_items")
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<ActionItem(task={self.task}, deadline={self.deadline})>"


class Prompt(Base):
    """
    Prompts table - user-defined categorization/reply/action prompts
    """
    __tablename__ = "prompts"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    prompt_type = Column(String, index=True)  # categorization, action_item, reply, summary
    content = Column(Text)
    description = Column(String, nullable=True)
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Prompt(name={self.name}, type={self.prompt_type})>"


class Draft(Base):
    """
    Drafts table - saved email drafts (never sent)
    """
    __tablename__ = "drafts"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(String, ForeignKey("emails.id"), nullable=True)  # Can be null for new emails
    gmail_draft_id = Column(String, nullable=True)  # Gmail's draft ID
    to_address = Column(String, index=True)
    cc = Column(String, nullable=True)
    bcc = Column(String, nullable=True)
    subject = Column(String)
    body = Column(Text)
    suggested_follow_ups = Column(JSON, nullable=True)  # List of follow-up suggestions
    status = Column(String, default="draft")  # draft, sent
    tone = Column(String, default="professional")  # professional, casual, formal
    
    # Relationship
    email = relationship("Email", back_populates="drafts")
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Draft(to={self.to_address}, subject={self.subject}, status={self.status})>"


class ProcessingLog(Base):
    """
    Processing Log table - track when emails were processed with which prompts
    """
    __tablename__ = "processing_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(String, ForeignKey("emails.id"))
    prompt_id = Column(Integer, ForeignKey("prompts.id"))
    prompt_type = Column(String)  # categorization, action_item, reply
    result = Column(JSON)  # The output from the LLM
    tokens_used = Column(Integer, nullable=True)
    processing_time_ms = Column(Integer)
    error = Column(String, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ProcessingLog(email_id={self.email_id}, type={self.prompt_type})>"
