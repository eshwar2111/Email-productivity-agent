"""
Test Gemini Service
Location: backend/test_gemini.py
"""

import sys
import os
from pathlib import Path

os.chdir(Path(__file__).parent.parent)
sys.path.insert(0, os.getcwd())

from backend.services.gemini_service import GeminiService


def test_gemini():
    print("\n" + "="*60)
    print("🧪 Testing Gemini AI Service")
    print("="*60 + "\n")
    
    service = GeminiService()
    
    # Test email examples
    test_emails = [
        {
            "name": "Important Work Email",
            "from": "boss@company.com",
            "subject": "Q4 Budget Finalization Required",
            "body": """Hi Team,

We need to finalize the Q4 budget by end of week. Please:
1. Review the attached spreadsheet
2. Submit departmental forecasts by Wednesday
3. Attend budget review meeting Friday 2 PM

This is critical for planning.

Best regards,
Finance Team"""
        },
        {
            "name": "Newsletter",
            "from": "newsletter@techsite.com",
            "subject": "Weekly Tech Digest #45",
            "body": """Welcome to this week's tech digest!

This week in tech:
- New AI model releases
- Cloud computing updates
- Security patches available
- Industry news roundup

Read more on our website..."""
        }
    ]
    
    for test_email in test_emails:
        print(f"\n{'='*60}")
        print(f"📧 Testing: {test_email['name']}")
        print(f"{'='*60}\n")
        
        # Categorize
        print("1️⃣ CATEGORIZATION")
        category = service.categorize_email(
            test_email['body'],
            test_email['subject'],
            test_email['from']
        )
        print(f"   Category: {category['category']}")
        print(f"   Confidence: {category['confidence']}")
        print(f"   Reason: {category['reason']}\n")
        
        # Extract actions
        print("2️⃣ ACTION EXTRACTION")
        actions = service.extract_action_items(test_email['body'], test_email['subject'])
        if actions['has_actions']:
            for i, item in enumerate(actions['items'], 1):
                print(f"   Action {i}: {item['task']}")
                print(f"             Priority: {item['priority']}, Deadline: {item.get('deadline', 'N/A')}")
        else:
            print("   No action items found\n")
        
        # Summarize
        print("\n3️⃣ SUMMARIZATION")
        summary = service.summarize_email(test_email['body'], test_email['subject'])
        print(f"   Summary: {summary['summary']}")
        print(f"   Sentiment: {summary['sentiment']}")
        print(f"   Action Required: {summary['action_required']}\n")
        
        # Generate reply
        print("4️⃣ REPLY GENERATION")
        reply = service.generate_reply(
            test_email['body'],
            test_email['subject'],
            test_email['from'],
            tone='professional'
        )
        print(f"   Reply Subject: {reply['reply_subject']}")
        print(f"   Reply Preview: {reply['reply_body'][:150]}...\n")
    
    print("="*60)
    print("✅ All Gemini tests completed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    test_gemini()
