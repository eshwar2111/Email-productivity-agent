"""
Email Routes
Location: backend/routes/emails.py

Endpoints:
- GET /emails - List emails
- GET /emails/{id} - Get single email
- POST /emails/process - Process with Gemini
- POST /emails/process/batch - Batch process
- GET /emails/category/{category} - Filter by category
- GET /emails/stats - Get statistics
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.db.database import get_db
from backend.db import crud, schemas
from backend.models.email_model import EmailResponse, EmailWithDetails
from backend.services.email_processor import EmailProcessor

router = APIRouter(prefix="/emails", tags=["emails"])


# ============================================
# EMAIL LISTING & RETRIEVAL
# ============================================

@router.get("/", response_model=List[EmailResponse])
async def list_emails(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    List all emails with pagination
    
    Query Parameters:
    - skip: Number of emails to skip (default: 0)
    - limit: Number of emails to return (default: 20, max: 100)
    
    Returns: List of emails sorted by date (newest first)
    """
    try:
        emails = crud.get_emails(db, skip=skip, limit=limit)
        return emails
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{email_id}", response_model=EmailWithDetails)
async def get_email_detail(
    email_id: str,
    db: Session = Depends(get_db)
):
    """
    Get single email with all details
    
    Includes:
    - Email content
    - Action items
    - Drafts
    - Processing history
    """
    try:
        email = crud.get_email(db, email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found")
        
        return {
            **email.__dict__,
            "action_items": crud.get_action_items_for_email(db, email_id),
            "drafts": crud.get_drafts_for_email(db, email_id)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# EMAIL PROCESSING
# ============================================

@router.post("/process/{email_id}")
async def process_email(
    email_id: str,
    db: Session = Depends(get_db)
):
    """
    Process single email with Gemini AI
    
    Operations:
    1. Categorizes email (Important, Newsletter, Spam, To-Do)
    2. Extracts action items with deadlines
    3. Generates summary and sentiment
    4. Creates intelligent reply draft
    5. Saves all results to database
    
    Returns: Processing results including category, actions, summary
    """
    try:
        # Verify email exists
        email = crud.get_email(db, email_id)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found")
        
        # Process with Gemini
        processor = EmailProcessor()
        result = processor.process_email(email_id)
        processor.close()
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error"))
        
        return {
            "success": True,
            "email_id": email_id,
            "category": result["category"],
            "actions_count": result["actions_count"],
            "summary": result["summary"],
            "processing_time_ms": result["processing_time_ms"],
            "message": "Email processed successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/batch")
async def batch_process_emails(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Batch process unprocessed emails
    
    Query Parameters:
    - limit: Max emails to process (default: 50, max: 100)
    
    Returns: Summary of batch processing with success/failure counts
    
    Note: Each email takes ~3-5 seconds, so 50 emails ~ 3-5 minutes
    """
    try:
        processor = EmailProcessor()
        result = processor.process_batch(limit=limit)
        processor.close()
        
        return {
            "success": True,
            "total_processed": result["total_processed"],
            "successful": result["successful"],
            "failed": result["failed"],
            "results": result["results"],
            "message": f"Batch processing complete: {result['successful']} succeeded, {result['failed']} failed"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# EMAIL FILTERING & CATEGORIZATION
# ============================================

@router.get("/category/{category}", response_model=List[EmailResponse])
async def get_emails_by_category(
    category: str,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get all emails in a specific category
    
    Valid categories:
    - Important: Urgent, requires immediate action
    - Newsletter: Subscriptions, updates
    - Spam: Unsolicited, phishing
    - To-Do: Contains action items
    - Uncategorized: Not yet processed
    """
    try:
        valid_categories = ["Important", "Newsletter", "Spam", "To-Do", "Uncategorized"]
        if category not in valid_categories:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid category. Valid: {', '.join(valid_categories)}"
            )
        
        emails = crud.get_emails_by_category(db, category, limit=limit)
        return emails
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# STATISTICS & ANALYTICS
# ============================================

@router.get("/stats/overview")
async def get_email_stats(db: Session = Depends(get_db)):
    """
    Get email statistics and breakdown
    
    Returns:
    - Total emails in system
    - Count by category
    - Pending action items
    - Saved drafts
    """
    try:
        stats = crud.get_email_stats(db)
        return {
            "total_emails": stats["total_emails"],
            "categories": stats["categories"],
            "pending_actions": stats["pending_actions"],
            "saved_drafts": stats["saved_drafts"],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/unprocessed")
async def get_unprocessed_count(db: Session = Depends(get_db)):
    """
    Get count of emails that haven't been processed yet
    """
    try:
        unprocessed = crud.get_unprocessed_emails(db, limit=1000)
        return {
            "unprocessed_count": len(unprocessed),
            "ready_to_process": True if len(unprocessed) > 0 else False
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/category-breakdown")
async def get_category_breakdown(db: Session = Depends(get_db)):
    """
    Get detailed category breakdown with percentages
    """
    try:
        stats = crud.get_email_stats(db)
        total = stats["total_emails"]
        
        if total == 0:
            return {"error": "No emails in system"}
        
        breakdown = {}
        for category, count in stats["categories"].items():
            percentage = (count / total) * 100
            breakdown[category] = {
                "count": count,
                "percentage": round(percentage, 2)
            }
        
        return {
            "total_emails": total,
            "breakdown": breakdown,
            "most_common": max(breakdown.items(), key=lambda x: x["count"])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# SYNC WITH GMAIL
# ============================================

@router.get("/emails/stats/category-breakdown")
async def get_category_breakdown(db: Session = Depends(get_db)):
    """
    Get detailed category breakdown with percentages.
    """
    try:
        stats = crud.get_email_stats(db)
        total = stats.get("total_emails", 0)
        categories = stats.get("categories", {})

        if total == 0 or not categories:
            return {
                "total_emails": total,
                "breakdown": {},
                "most_common": None,
            }

        breakdown = {}
        for category, count in categories.items():
            percentage = (count / total) * 100 if total > 0 else 0
            breakdown[category] = {
                "count": count,
                "percentage": round(percentage, 2),
            }

        most_common = None
        if breakdown:
            most_common = max(
                breakdown.items(), key=lambda x: x[1]["count"]
            )[0]

        return {
            "total_emails": total,
            "breakdown": breakdown,
            "most_common": most_common,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/batch/", tags=["emails"])
async def batch_process_emails(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Batch process unprocessed emails with Gemini AI.
    """
    try:
        processor = EmailProcessor()
        result = processor.process_batch(limit=limit)
        processor.close()

        return {
            "success": True,
            "total_processed": result["total_processed"],
            "successful": result["successful"],
            "failed": result["failed"],
            "results": result["results"],
            "message": f"Batch processing complete: {result['successful']} succeeded, {result['failed']} failed",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sync-gmail/")
async def sync_emails_from_gmail(
    max_results: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Fetch new emails from Gmail and store in database.
    """
    try:
        from backend.services.gmail_service import GmailService
        from backend.services.gmail_auth import GmailAuth

        # Authenticate
        creds = GmailAuth.authenticate()
        gmail = GmailService(creds)

        # Fetch emails from Gmail service
        emails = gmail.get_emails(max_results=max_results)

        added = 0
        duplicates = 0

        for email_data in emails:
            # Gmail returns 'id'; map it to gmail_id
            gmail_id = email_data.get("id")
            if not gmail_id:
                continue  # skip weird entries

            # set gmail_id in dict so create_email can read it
            email_data["gmail_id"] = gmail_id

            if not crud.email_exists(db, gmail_id):
                crud.create_email(db, email_data)
                added += 1
            else:
                duplicates += 1

        return {
            "success": True,
            "emails_fetched": len(emails),
            "emails_added": added,
            "duplicates_skipped": duplicates,
            "message": f"Synced {added} new emails from Gmail",
        }
    except Exception as e:
        # Let FastAPI return the real error message to you
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# HEALTH CHECK
# ============================================

@router.get("/health")
async def email_routes_health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "emails"}
