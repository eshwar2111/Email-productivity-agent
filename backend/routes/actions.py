"""
Action Item Routes
Location: backend/routes/actions.py

Endpoints:
- GET /actions - List pending actions
- GET /actions/{id} - Get single action
- PUT /actions/{id}/complete - Mark complete
- DELETE /actions/{id} - Delete action
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.db.database import get_db
from backend.db import crud
from backend.models.email_model import ActionItemResponse

router = APIRouter(prefix="/actions", tags=["actions"])


@router.get("/", response_model=List[ActionItemResponse])
async def list_pending_actions(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    List all incomplete action items sorted by deadline
    
    Query Parameters:
    - limit: Max actions to return (default: 50, max: 100)
    """
    try:
        actions = crud.get_pending_action_items(db, limit=limit)
        return actions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{action_id}", response_model=ActionItemResponse)
async def get_action(
    action_id: int,
    db: Session = Depends(get_db)
):
    """Get single action item"""
    try:
        action = db.query(crud.schemas.ActionItem).filter(
            crud.schemas.ActionItem.id == action_id
        ).first()
        
        if not action:
            raise HTTPException(status_code=404, detail="Action not found")
        return action
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{action_id}/complete")
async def mark_action_complete(
    action_id: int,
    db: Session = Depends(get_db)
):
    """Mark action item as complete"""
    try:
        action = crud.mark_action_item_complete(db, action_id)
        if not action:
            raise HTTPException(status_code=404, detail="Action not found")
        
        return {
            "success": True,
            "action_id": action_id,
            "task": action.task,
            "completed": True,
            "message": "Action marked as complete"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/email/{email_id}", response_model=List[ActionItemResponse])
async def get_actions_for_email(
    email_id: str,
    db: Session = Depends(get_db)
):
    """Get all action items for specific email"""
    try:
        actions = crud.get_action_items_for_email(db, email_id)
        return actions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def actions_health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "actions"}
