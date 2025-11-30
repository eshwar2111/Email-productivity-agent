"""
Prompt Routes
Location: backend/routes/prompts.py

Endpoints:
- GET /prompts - List all prompts
- GET /prompts/{id} - Get single prompt
- POST /prompts - Create prompt
- PUT /prompts/{id} - Edit prompt
- DELETE /prompts/{id} - Delete prompt
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.db.database import get_db
from backend.db import crud
from backend.models.prompt_model import PromptResponse, PromptCreate, PromptUpdate

router = APIRouter(prefix="/prompts", tags=["prompts"])


@router.get("/", response_model=List[PromptResponse])
async def list_prompts(
    prompt_type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    List all prompts, optionally filtered by type
    
    Query Parameters:
    - prompt_type: Filter by type (categorization, action_item, reply, summary)
    """
    try:
        if prompt_type:
            prompts = crud.get_prompts_by_type(db, prompt_type)
        else:
            prompts = crud.get_all_prompts(db)
        return prompts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{prompt_id}", response_model=PromptResponse)
async def get_prompt(
    prompt_id: int,
    db: Session = Depends(get_db)
):
    """Get single prompt"""
    try:
        prompt = crud.get_prompt(db, prompt_id)
        if not prompt:
            raise HTTPException(status_code=404, detail="Prompt not found")
        return prompt
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/", response_model=PromptResponse)
async def create_prompt(
    prompt: PromptCreate,
    db: Session = Depends(get_db)
):
    """
    Create new prompt
    
    Request Body:
    {
        "name": "Custom Categorization",
        "prompt_type": "categorization",
        "content": "Custom prompt content...",
        "description": "Optional description",
        "is_default": false
    }
    
    Prompt Types:
    - categorization: For email categorization
    - action_item: For action extraction
    - reply: For reply generation
    - summary: For email summarization
    """
    try:
        new_prompt = crud.create_prompt(
            db,
            name=prompt.name,
            prompt_type=prompt.prompt_type,
            content=prompt.content,
            description=prompt.description,
            is_default=prompt.is_default
        )
        return new_prompt
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{prompt_id}", response_model=PromptResponse)
async def update_prompt(
    prompt_id: int,
    prompt_update: PromptUpdate,
    db: Session = Depends(get_db)
):
    """
    Edit prompt
    
    Request Body (all optional):
    {
        "content": "Updated content",
        "description": "Updated description"
    }
    """
    try:
        updated = crud.update_prompt(
            db,
            prompt_id,
            content=prompt_update.content,
            description=prompt_update.description
        )
        if not updated:
            raise HTTPException(status_code=404, detail="Prompt not found")
        return updated
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{prompt_id}")
async def delete_prompt(
    prompt_id: int,
    db: Session = Depends(get_db)
):
    """Delete prompt (soft delete - sets is_active to False)"""
    try:
        success = crud.delete_prompt(db, prompt_id)
        if not success:
            raise HTTPException(status_code=404, detail="Prompt not found")
        return {"success": True, "message": "Prompt deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/type/{prompt_type}", response_model=List[PromptResponse])
async def get_prompts_by_type(
    prompt_type: str,
    db: Session = Depends(get_db)
):
    """Get all prompts of specific type"""
    try:
        valid_types = ["categorization", "action_item", "reply", "summary"]
        if prompt_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid type. Valid: {', '.join(valid_types)}"
            )
        
        prompts = crud.get_prompts_by_type(db, prompt_type)
        return prompts
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def prompts_health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "prompts"}
