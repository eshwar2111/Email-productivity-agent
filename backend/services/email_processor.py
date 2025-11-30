"""
Email Processor - Orchestrates Gemini + Database
Location: backend/services/email_processor.py

Processes emails with Gemini AI and stores results in database
"""

from backend.services.gemini_service import GeminiService
from backend.db.database import SessionLocal
from backend.db import crud
from backend.db import schemas
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json


class EmailProcessor:
    """
    Processes emails with Gemini and stores in database
    
    Usage:
        processor = EmailProcessor()
        
        # Process single email
        result = processor.process_email(email_id)
        
        # Process all unprocessed emails
        results = processor.process_batch()
        
        # Get processed email with all details
        email_data = processor.get_email_with_processing(email_id)
    """
    
    def __init__(self):
        """Initialize processor"""
        self.gemini = GeminiService()
        self.db = SessionLocal()
    
    def process_email(self, email_id: str) -> Dict[str, Any]:
        """
        Process single email with Gemini and save results
        
        Args:
            email_id: Email ID from database
        
        Returns:
            {
                "success": true,
                "email_id": "...",
                "category": "Important",
                "actions_count": 2,
                "summary": "...",
                "processing_time_ms": 5000
            }
        """
        try:
            # Get email from database
            email = crud.get_email(self.db, email_id)
            if not email:
                return {"success": False, "error": "Email not found"}
            
            # Skip if already processed
            if email.is_processed:
                return {"success": False, "error": "Email already processed"}
            
            # Process with Gemini
            processing_result = self.gemini.process_full_email(
                email_text=email.body,
                subject=email.subject,
                sender=email.sender
            )
            
            if "error" in processing_result:
                return {"success": False, "error": processing_result["error"]}
            
            # Extract results
            categorization = processing_result["categorization"]
            actions = processing_result["actions"]
            summary = processing_result["summary"]
            reply = processing_result["reply"]
            
            # Update email category
            crud.update_email_category(self.db, email_id, categorization["category"])
            
            # Create action items
            action_count = 0
            for item in actions.get("items", []):
                deadline = None
                if item.get("deadline"):
                    try:
                        deadline = datetime.strptime(item["deadline"], "%Y-%m-%d")
                    except:
                        pass
                
                crud.create_action_item(
                    self.db,
                    email_id=email_id,
                    task=item.get("task", ""),
                    deadline=deadline,
                    priority=item.get("priority", "medium")
                )
                action_count += 1
            
            # Create reply draft
            crud.create_draft(
                self.db,
                to_address=email.sender,
                subject=reply.get("reply_subject", f"Re: {email.subject}"),
                body=reply.get("reply_body", ""),
                email_id=email_id,
                tone=reply.get("tone_applied", "professional")
            )
            
            # Log processing
            self._log_processing(
                email_id=email_id,
                prompt_id=None,
                prompt_type="full_processing",
                result={
                    "categorization": categorization,
                    "actions": actions,
                    "summary": summary,
                    "reply": reply
                },
                tokens_used=None,
                processing_time_ms=processing_result.get("processing_time_ms", 0)
            )
            
            return {
                "success": True,
                "email_id": email_id,
                "category": categorization["category"],
                "actions_count": action_count,
                "summary": summary.get("summary", ""),
                "processing_time_ms": processing_result.get("processing_time_ms", 0)
            }
        
        except Exception as e:
            print(f"❌ Error processing email {email_id}: {e}")
            return {"success": False, "error": str(e)}
    
    def process_batch(self, limit: int = 50) -> Dict[str, Any]:
        """
        Process all unprocessed emails
        
        Args:
            limit: Max emails to process
        
        Returns:
            {
                "total_processed": 10,
                "successful": 9,
                "failed": 1,
                "results": [...]
            }
        """
        # Get unprocessed emails
        unprocessed = crud.get_unprocessed_emails(self.db, limit=limit)
        
        results = []
        successful = 0
        failed = 0
        
        for email in unprocessed:
            result = self.process_email(email.id)
            results.append(result)
            
            if result.get("success"):
                successful += 1
            else:
                failed += 1
        
        return {
            "total_processed": len(results),
            "successful": successful,
            "failed": failed,
            "results": results
        }
    
    def get_email_with_processing(self, email_id: str) -> Dict[str, Any]:
        """
        Get email with all processing results
        
        Returns:
            {
                "email": {...},
                "actions": [...],
                "drafts": [...],
                "processing_logs": [...]
            }
        """
        email = crud.get_email(self.db, email_id)
        if not email:
            return {"error": "Email not found"}
        
        actions = crud.get_action_items_for_email(self.db, email_id)
        drafts = crud.get_drafts_for_email(self.db, email_id)
        
        return {
            "email": {
                "id": email.id,
                "sender": email.sender,
                "subject": email.subject,
                "category": email.category,
                "is_processed": email.is_processed,
                "created_at": email.created_at.isoformat()
            },
            "actions": [
                {
                    "id": a.id,
                    "task": a.task,
                    "priority": a.priority,
                    "deadline": a.deadline.isoformat() if a.deadline else None,
                    "is_completed": a.is_completed
                }
                for a in actions
            ],
            "drafts": [
                {
                    "id": d.id,
                    "to": d.to_address,
                    "subject": d.subject,
                    "body": d.body[:200] + "..." if len(d.body) > 200 else d.body,
                    "tone": d.tone,
                    "status": d.status
                }
                for d in drafts
            ]
        }
    
    def _log_processing(self, email_id: str, prompt_id: Optional[int], prompt_type: str,
                       result: Dict[str, Any], tokens_used: Optional[int], 
                       processing_time_ms: int):
        """Log processing to database"""
        try:
            # Create processing log record
            log_entry = schemas.ProcessingLog(
                email_id=email_id,
                prompt_id=prompt_id,
                prompt_type=prompt_type,
                result=result,
                tokens_used=tokens_used,
                processing_time_ms=processing_time_ms
            )
            self.db.add(log_entry)
            self.db.commit()
        except Exception as e:
            print(f"⚠️ Error logging processing: {e}")
    
    def close(self):
        """Close database connection"""
        self.db.close()


# ============================================
# TESTING
# ============================================

if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    
    print("\n" + "="*60)
    print("🧪 Testing Email Processor")
    print("="*60 + "\n")
    
    processor = EmailProcessor()
    
    # Process batch
    print("📍 Processing batch...")
    result = processor.process_batch(limit=10)
    print(f"✅ Processed: {result['successful']} successful, {result['failed']} failed\n")
    
    # Get stats
    stats = crud.get_email_stats(processor.db)
    print("📊 Database Statistics:")
    print(f"   Total Emails: {stats['total_emails']}")
    print(f"   Pending Actions: {stats['pending_actions']}")
    print(f"   Saved Drafts: {stats['saved_drafts']}\n")
    
    processor.close()
    
    print("="*60)
    print("✅ All tests completed!")
    print("="*60)
