import os
from dotenv import load_dotenv

load_dotenv()

GMAIL_CREDENTIALS_PATH = os.getenv('GMAIL_CREDENTIALS_PATH', 'backend/config/credentials.json')
GMAIL_TOKEN_PATH = os.getenv('GMAIL_TOKEN_PATH', 'tokens/token.pickle')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data/emails.db')
DEBUG = os.getenv('DEBUG', 'False') == 'True'
MAX_EMAILS_PER_SYNC = int(os.getenv('MAX_EMAILS_PER_SYNC', '50'))
API_PORT = int(os.getenv('API_PORT', '8000'))
API_HOST = os.getenv('API_HOST', '127.0.0.1')

if not GEMINI_API_KEY:
    raise ValueError("❌ GEMINI_API_KEY not set in .env file")

print("✅ Configuration loaded")