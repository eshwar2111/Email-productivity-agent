import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from services.gmail_auth import GmailAuth
from services.gmail_service import GmailService


def test_authentication():
    print("\n" + "="*60)
    print("🧪 Testing Gmail Authentication")
    print("="*60)
    
    print("\n📍 Step 1: Authenticating...")
    print("   ⚠️  A browser window will open\n")
    
    try:
        creds = GmailAuth.authenticate()
        print("✅ Authentication successful!")
        print(f"   Token saved to: tokens/token.pickle\n")
    except Exception as e:
        print(f"❌ Failed: {e}\n")
        return False
    
    print("📍 Step 2: Creating Gmail service...")
    try:
        gmail = GmailService(creds)
        print("✅ Service created!\n")
    except Exception as e:
        print(f"❌ Failed: {e}\n")
        return False
    
    print("📍 Step 3: Fetching emails...")
    try:
        emails = gmail.get_emails(max_results=5)
        print(f"✅ Fetched {len(emails)} emails!\n")
        
        if emails:
            for i, email in enumerate(emails, 1):
                print(f"   📧 Email {i}:")
                print(f"      From: {email['sender']}")
                print(f"      Subject: {email['subject']}\n")
    except Exception as e:
        print(f"❌ Failed: {e}\n")
        return False
    
    print("="*60)
    print("✅ All tests passed!")
    print("="*60 + "\n")
    
    return True


if __name__ == "__main__":
    success = test_authentication()
    sys.exit(0 if success else 1)
