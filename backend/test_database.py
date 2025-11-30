"""
Test database setup and CRUD operations
Location: backend/test_database.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db.database import SessionLocal, init_db
from backend.db import crud
from datetime import datetime, timedelta

def test_database():
    print("\n" + "="*60)
    print("🧪 Testing Database Layer")
    print("="*60)
    
    # Initialize database
    print("\n📍 Step 1: Initializing database...")
    init_db()
    print("✅ Database initialized\n")
    
    db = SessionLocal()
    
    # Test: Create default prompts
    print("📍 Step 2: Creating default prompts...")
    
    categorization_prompt = crud.create_prompt(
        db,
        name="Categorization",
        prompt_type="categorization",
        content="Categorize emails into: Important, Newsletter, Spam, To-Do",
        is_default=True
    )
    print(f"✅ Created: {categorization_prompt.name}")
    
    action_prompt = crud.create_prompt(
        db,
        name="Action Items",
        prompt_type="action_item",
        content="Extract tasks from email in JSON format",
        is_default=True
    )
    print(f"✅ Created: {action_prompt.name}\n")
    
    # Test: Create sample email
    print("📍 Step 3: Creating sample email...")
    
    email = crud.create_email(
        db,
        {
            'gmail_id': 'test_123',
            'thread_id': 'thread_123',
            'sender': 'boss@company.com',
            'subject': 'Meeting Tomorrow',
            'body': 'We need to discuss Q4 results...',
            'date': datetime.utcnow()
        }
    )
    print(f"✅ Created: {email.subject} from {email.sender}\n")
    
    # Test: Create action item
    print("📍 Step 4: Creating action item...")
    
    action = crud.create_action_item(
        db,
        email_id=email.id,
        task="Prepare Q4 presentation",
        deadline=datetime.utcnow() + timedelta(days=1),
        priority="high"
    )
    print(f"✅ Created: {action.task} (Priority: {action.priority})\n")
    
    # Test: Create draft
    print("📍 Step 5: Creating draft...")
    
    draft = crud.create_draft(
        db,
        to_address='boss@company.com',
        subject='Re: Meeting Tomorrow',
        body='Thank you for the meeting request. I will have the presentation ready.',
        email_id=email.id,
        tone='professional'
    )
    print(f"✅ Created: Draft to {draft.to_address}\n")
    
    # Test: Get statistics
    print("📍 Step 6: Getting database statistics...")
    
    stats = crud.get_email_stats(db)
    print("📊 Statistics:")
    print(f"   Total Emails: {stats['total_emails']}")
    print(f"   Pending Actions: {stats['pending_actions']}")
    print(f"   Saved Drafts: {stats['saved_drafts']}")
    print(f"   Categories: {stats['categories']}\n")
    
    # Test: Query data
    print("📍 Step 7: Querying data...")
    
    all_emails = crud.get_emails(db)
    print(f"✅ Found {len(all_emails)} emails")
    
    all_prompts = crud.get_all_prompts(db)
    print(f"✅ Found {len(all_prompts)} prompts")
    
    pending_actions = crud.get_pending_action_items(db)
    print(f"✅ Found {len(pending_actions)} pending actions")
    
    drafts = crud.get_all_drafts(db)
    print(f"✅ Found {len(drafts)} drafts\n")
    
    db.close()
    
    print("="*60)
    print("✅ All database tests passed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    test_database()
