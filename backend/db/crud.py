"""
CRUD Operations for Database
Location: backend/db/crud.py
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime
from . import schemas
from typing import List, Optional, Dict, Any
from datetime import datetime
from email.utils import parsedate_to_datetime

# ============================================
# EMAIL OPERATIONS
# ============================================

def create_email(db: Session, email_data: Dict[str, Any]) -> schemas.Email:
    """Create new email record from Gmail data dict."""
    # Gmail returns 'id'; we store it as gmail_id
    gmail_id = email_data.get("gmail_id") or email_data.get("id")
    raw_date = email_data.get("date")
    if isinstance(raw_date, datetime):
        date_value = raw_date
    elif isinstance(raw_date, str):
        try:
            # e.g. "Sun, 30 Nov 2025 16:30:57 +0000 (UTC)"
            date_value = parsedate_to_datetime(raw_date)
        except Exception:
            date_value = datetime.utcnow()
    else:
        date_value = datetime.utcnow()
    db_email = schemas.Email(
        id=email_data.get("id") or gmail_id,
        gmail_id=gmail_id,
        thread_id=email_data.get("thread_id", ""),
        sender=email_data.get("sender", "Unknown"),
        subject=email_data.get("subject", "(No Subject)"),
        body=email_data.get("body", ""),
        date=date_value,
        category=email_data.get("category", "Uncategorized"),
        is_read=email_data.get("is_read", False),
        is_processed=email_data.get("is_processed", False),
    )
    db.add(db_email)
    db.commit()
    db.refresh(db_email)
    return db_email


def get_email(db: Session, email_id: str) -> Optional[schemas.Email]:
    """Get email by ID"""
    return db.query(schemas.Email).filter(schemas.Email.id == email_id).first()


def get_emails(db: Session, skip: int = 0, limit: int = 20) -> List[schemas.Email]:
    """Get multiple emails with pagination"""
    return db.query(schemas.Email).order_by(desc(schemas.Email.date)).offset(skip).limit(limit).all()


def get_emails_by_category(db: Session, category: str, limit: int = 20) -> List[schemas.Email]:
    """Get emails by category"""
    return db.query(schemas.Email).filter(
        schemas.Email.category == category
    ).order_by(desc(schemas.Email.date)).limit(limit).all()


def get_unprocessed_emails(db: Session, limit: int = 50) -> List[schemas.Email]:
    """Get emails that haven't been categorized yet"""
    return db.query(schemas.Email).filter(
        schemas.Email.is_processed == False
    ).order_by(desc(schemas.Email.date)).limit(limit).all()


def update_email_category(db: Session, email_id: str, category: str) -> Optional[schemas.Email]:
    """Update email category after processing"""
    db_email = get_email(db, email_id)
    if db_email:
        db_email.category = category
        db_email.is_processed = True
        db_email.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_email)
    return db_email


def email_exists(db: Session, gmail_id: str) -> bool:
    """Check if email already exists"""
    return db.query(schemas.Email).filter(
        schemas.Email.gmail_id == gmail_id
    ).first() is not None


# ============================================
# ACTION ITEM OPERATIONS
# ============================================

def create_action_item(db: Session, email_id: str, task: str, deadline: Optional[datetime] = None, priority: str = "medium") -> schemas.ActionItem:
    """Create new action item"""
    db_item = schemas.ActionItem(
        email_id=email_id,
        task=task,
        deadline=deadline,
        priority=priority
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def get_action_items_for_email(db: Session, email_id: str) -> List[schemas.ActionItem]:
    """Get all action items for an email"""
    return db.query(schemas.ActionItem).filter(
        schemas.ActionItem.email_id == email_id
    ).all()


def get_pending_action_items(db: Session, limit: int = 50) -> List[schemas.ActionItem]:
    """Get incomplete action items"""
    return db.query(schemas.ActionItem).filter(
        schemas.ActionItem.is_completed == False
    ).order_by(schemas.ActionItem.deadline).limit(limit).all()


def mark_action_item_complete(db: Session, item_id: int) -> Optional[schemas.ActionItem]:
    """Mark action item as complete"""
    db_item = db.query(schemas.ActionItem).filter(schemas.ActionItem.id == item_id).first()
    if db_item:
        db_item.is_completed = True
        db_item.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_item)
    return db_item


# ============================================
# PROMPT OPERATIONS
# ============================================

def create_prompt(db: Session, name: str, prompt_type: str, content: str, description: str = None, is_default: bool = False) -> schemas.Prompt:
    """Create new prompt template"""
    db_prompt = schemas.Prompt(
        name=name,
        prompt_type=prompt_type,
        content=content,
        description=description,
        is_default=is_default
    )
    db.add(db_prompt)
    db.commit()
    db.refresh(db_prompt)
    return db_prompt


def get_prompt(db: Session, prompt_id: int) -> Optional[schemas.Prompt]:
    """Get prompt by ID"""
    return db.query(schemas.Prompt).filter(schemas.Prompt.id == prompt_id).first()


def get_prompt_by_name(db: Session, name: str) -> Optional[schemas.Prompt]:
    """Get prompt by name"""
    return db.query(schemas.Prompt).filter(schemas.Prompt.name == name).first()


def get_prompts_by_type(db: Session, prompt_type: str) -> List[schemas.Prompt]:
    """Get all prompts of a specific type"""
    return db.query(schemas.Prompt).filter(
        and_(
            schemas.Prompt.prompt_type == prompt_type,
            schemas.Prompt.is_active == True
        )
    ).all()


def get_all_prompts(db: Session) -> List[schemas.Prompt]:
    """Get all active prompts"""
    return db.query(schemas.Prompt).filter(schemas.Prompt.is_active == True).all()


def update_prompt(db: Session, prompt_id: int, content: str = None, description: str = None) -> Optional[schemas.Prompt]:
    """Update prompt content"""
    db_prompt = get_prompt(db, prompt_id)
    if db_prompt:
        if content:
            db_prompt.content = content
        if description:
            db_prompt.description = description
        db_prompt.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_prompt)
    return db_prompt


def delete_prompt(db: Session, prompt_id: int) -> bool:
    """Soft delete prompt (set is_active to False)"""
    db_prompt = get_prompt(db, prompt_id)
    if db_prompt:
        db_prompt.is_active = False
        db.commit()
        return True
    return False


# ============================================
# DRAFT OPERATIONS
# ============================================

def create_draft(db: Session, to_address: str, subject: str, body: str, email_id: str = None, tone: str = "professional") -> schemas.Draft:
    """Create new draft"""
    db_draft = schemas.Draft(
        email_id=email_id,
        to_address=to_address,
        subject=subject,
        body=body,
        tone=tone
    )
    db.add(db_draft)
    db.commit()
    db.refresh(db_draft)
    return db_draft


def get_draft(db: Session, draft_id: int) -> Optional[schemas.Draft]:
    """Get draft by ID"""
    return db.query(schemas.Draft).filter(schemas.Draft.id == draft_id).first()


def get_drafts_for_email(db: Session, email_id: str) -> List[schemas.Draft]:
    """Get all drafts for an email"""
    return db.query(schemas.Draft).filter(
        schemas.Draft.email_id == email_id
    ).order_by(desc(schemas.Draft.created_at)).all()


def get_all_drafts(db: Session, limit: int = 50) -> List[schemas.Draft]:
    """Get all drafts (unsent)"""
    return db.query(schemas.Draft).filter(
        schemas.Draft.status == "draft"
    ).order_by(desc(schemas.Draft.created_at)).limit(limit).all()


def update_draft(db: Session, draft_id: int, subject: str = None, body: str = None) -> Optional[schemas.Draft]:
    """Update draft content"""
    db_draft = get_draft(db, draft_id)
    if db_draft:
        if subject:
            db_draft.subject = subject
        if body:
            db_draft.body = body
        db_draft.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_draft)
    return db_draft


def mark_draft_sent(db: Session, draft_id: int, gmail_message_id: str = None) -> Optional[schemas.Draft]:
    """Mark draft as sent"""
    db_draft = get_draft(db, draft_id)
    if db_draft:
        db_draft.status = "sent"
        db_draft.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_draft)
    return db_draft


def delete_draft(db: Session, draft_id: int) -> bool:
    """Delete a draft"""
    db_draft = get_draft(db, draft_id)
    if db_draft:
        db.delete(db_draft)
        db.commit()
        return True
    return False


# ============================================
# STATISTICS
# ============================================

def get_email_stats(db: Session) -> Dict[str, Any]:
    """Get email statistics"""
    total_emails = db.query(schemas.Email).count()
    categories = {}
    
    for category in ["Important", "Newsletter", "Spam", "To-Do", "Uncategorized"]:
        count = db.query(schemas.Email).filter(
            schemas.Email.category == category
        ).count()
        categories[category] = count
    
    pending_items = db.query(schemas.ActionItem).filter(
        schemas.ActionItem.is_completed == False
    ).count()
    
    draft_count = db.query(schemas.Draft).filter(
        schemas.Draft.status == "draft"
    ).count()
    
    return {
        "total_emails": total_emails,
        "categories": categories,
        "pending_actions": pending_items,
        "saved_drafts": draft_count
    }
def email_exists(db: Session, gmail_id: str) -> bool:
    """Check if email already exists"""
    return db.query(schemas.Email).filter(
        schemas.Email.gmail_id == gmail_id
    ).first() is not None

def mark_draft_sent(db: Session, draft_id: int, gmail_draft_id: str) -> schemas.Draft:
    """Mark draft as sent"""
    draft = db.query(schemas.Draft).filter(schemas.Draft.id == draft_id).first()
    if draft:
        draft.status = "sent"
        db.commit()
        db.refresh(draft)
    return draft

def update_email_category(db: Session, email_id: str, category: str) -> schemas.Email:
    """Update email category after AI processing"""
    email = db.query(schemas.Email).filter(schemas.Email.id == email_id).first()
    if email:
        email.category = category
        db.commit()
        db.refresh(email)
    return email
def mark_action_item_complete(db: Session, action_id: int) -> schemas.ActionItem:
    """Mark action item as complete"""
    action = db.query(schemas.ActionItem).filter(
        schemas.ActionItem.id == action_id
    ).first()
    if action:
        action.is_completed = True
        db.commit()
        db.refresh(action)
    return action