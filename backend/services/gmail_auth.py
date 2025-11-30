import os
import pickle
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from dotenv import load_dotenv

load_dotenv()

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

CREDENTIALS_FILE = Path(__file__).parent.parent / 'config' / 'credentials.json'
TOKEN_FILE = Path(__file__).parent.parent.parent / 'tokens' / 'token.pickle'


class GmailAuth:
    @staticmethod
    def authenticate():
        creds = None
        
        if TOKEN_FILE.exists():
            print("📦 Loading saved token...")
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("🔄 Refreshing token...")
                creds.refresh(Request())
            else:
                print("🔐 Opening browser for Gmail authorization...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE,
                    SCOPES
                )
                creds = flow.run_local_server(port=0)
        
        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
        
        return creds


if __name__ == "__main__":
    try:
        creds = GmailAuth.authenticate()
        print("✅ Authentication successful!")
    except Exception as e:
        print(f"❌ Error: {e}")
