"""
Draft Routes
Location: backend/routes/drafts.py

Endpoints:
- GET /drafts - List all drafts
- GET /drafts/{id} - Get single draft
- PUT /drafts/{id} - Edit draft
- POST /drafts/{id}/send - Send to Gmail
- DELETE /drafts/{id} - Delete draft
- POST /drafts - Create new draft
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, EmailStr
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.db.database import get_db
from backend.db import crud
from backend.models.draft_model import DraftResponse, DraftCreate, DraftUpdate
from backend.services.gmail_service import GmailService
from backend.services.gmail_auth import GmailAuth

router = APIRouter(prefix="/drafts", tags=["drafts"])


# ============================================
# DRAFT LISTING
# ============================================

@router.get("/", response_model=List[DraftResponse])
async def list_drafts(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    List all unsent drafts
    
    Query Parameters:
    - limit: Max drafts to return (default: 50, max: 100)
    """
    try:
        drafts = crud.get_all_drafts(db, limit=limit)
        return drafts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{draft_id}", response_model=DraftResponse)
async def get_draft(
    draft_id: int,
    db: Session = Depends(get_db)
):
    """Get single draft with full details"""
    try:
        draft = crud.get_draft(db, draft_id)
        if not draft:
            raise HTTPException(status_code=404, detail="Draft not found")
        return draft
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/email/{email_id}", response_model=List[DraftResponse])
async def get_drafts_for_email(
    email_id: str,
    db: Session = Depends(get_db)
):
    """Get all drafts for specific email"""
    try:
        drafts = crud.get_drafts_for_email(db, email_id)
        return drafts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# DRAFT MANAGEMENT
# ============================================

@router.post("/", response_model=DraftResponse)
async def create_draft(
    draft: DraftCreate,
    db: Session = Depends(get_db)
):
    """
    Create new draft
    
    Request Body:
    {
        "to_address": "recipient@example.com",
        "subject": "Email subject",
        "body": "Email body",
        "email_id": "optional-email-id",
        "tone": "professional"
    }
    """
    try:
        new_draft = crud.create_draft(
            db,
            to_address=draft.to_address,
            subject=draft.subject,
            body=draft.body,
            email_id=draft.email_id,
            tone=draft.tone
        )
        return new_draft
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{draft_id}", response_model=DraftResponse)
async def update_draft(
    draft_id: int,
    draft_update: DraftUpdate,
    db: Session = Depends(get_db)
):
    """
    Edit draft content
    
    Request Body (all optional):
    {
        "subject": "New subject",
        "body": "New body",
        "tone": "casual"
    }
    """
    try:
        updated_draft = crud.update_draft(
            db,
            draft_id,
            subject=draft_update.subject,
            body=draft_update.body
        )
        if not updated_draft:
            raise HTTPException(status_code=404, detail="Draft not found")
        return updated_draft
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{draft_id}")
async def delete_draft(
    draft_id: int,
    db: Session = Depends(get_db)
):
    """Delete draft (not recoverable)"""
    try:
        success = crud.delete_draft(db, draft_id)
        if not success:
            raise HTTPException(status_code=404, detail="Draft not found")
        return {"success": True, "message": "Draft deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# DRAFT SENDING
# ============================================

@router.post("/{draft_id}/send")
async def send_draft(
    draft_id: int,
    db: Session = Depends(get_db)
):
    """
    Send draft to Gmail
    
    Important:
    - Draft must exist
    - Will be sent from authenticated Gmail account
    - Cannot be undone
    - Draft marked as "sent" in database
    """
    try:
        # Get draft
        draft = crud.get_draft(db, draft_id)
        if not draft:
            raise HTTPException(status_code=404, detail="Draft not found")
        
        # Already sent?
        if draft.status == "sent":
            raise HTTPException(status_code=400, detail="Draft already sent")
        
        # Send via Gmail
        try:
            creds = GmailAuth.authenticate()
            gmail = GmailService(creds)
            
            # Create and send email
            gmail_draft_id = gmail.create_draft(
                to=draft.to_address,
                subject=draft.subject,
                body=draft.body
            )
            
            # Mark as sent
            crud.mark_draft_sent(db, draft_id, gmail_draft_id)
            
            return {
                "success": True,
                "draft_id": draft_id,
                "sent_to": draft.to_address,
                "subject": draft.subject,
                "gmail_draft_id": gmail_draft_id,
                "message": "Draft sent successfully"
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to send: {str(e)}")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# HEALTH CHECK
# ============================================

@router.get("/health")
async def drafts_health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "drafts"}
