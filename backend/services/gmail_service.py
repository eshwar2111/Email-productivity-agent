import base64
from email.mime.text import MIMEText
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GmailService:
    def __init__(self, credentials):
        self.service = build('gmail', 'v1', credentials=credentials)
    
    def get_emails(self, max_results=20, query=''):
        try:
            results = self.service.users().messages().list(
                userId='me',
                maxResults=max_results,
                q=query
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                email_data = self.get_email_details(message['id'])
                if email_data:
                    emails.append(email_data)
            
            return emails
        
        except HttpError as error:
            print(f"❌ Error: {error}")
            return []
    
    def get_email_details(self, message_id):
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            headers = message['payload']['headers']
            email_data = {
                'id': message_id,
                'threadId': message['threadId'],
                'sender': next(
                    (h['value'] for h in headers if h['name'] == 'From'),
                    'Unknown'
                ),
                'subject': next(
                    (h['value'] for h in headers if h['name'] == 'Subject'),
                    '(No Subject)'
                ),
                'date': next(
                    (h['value'] for h in headers if h['name'] == 'Date'),
                    ''
                ),
                'body': self._get_email_body(message['payload'])
            }
            
            return email_data
        
        except HttpError as error:
            print(f"❌ Error: {error}")
            return None
    
    def _get_email_body(self, payload):
        try:
            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data', '')
                        if data:
                            return base64.urlsafe_b64decode(data).decode('utf-8')
            else:
                data = payload['body'].get('data', '')
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8')
            
            return '(No body content)'
        
        except Exception as e:
            print(f"⚠️ Error: {e}")
            return '(Could not parse body)'
    
    def create_draft(self, to, subject, body):
        try:
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject
            
            raw_message = base64.urlsafe_b64encode(
                message.as_string().encode('utf-8')
            ).decode('utf-8')
            
            draft_object = {
                'message': {
                    'raw': raw_message
                }
            }
            
            draft = self.service.users().drafts().create(
                userId='me',
                body=draft_object
            ).execute()
            
            return draft['id']
        
        except HttpError as error:
            print(f"❌ Error: {error}")
            return None
    
    def get_labels(self):
        try:
            results = self.service.users().labels().list(userId='me').execute()
            return results.get('labels', [])
        except HttpError as error:
            print(f"❌ Error: {error}")
            return []
