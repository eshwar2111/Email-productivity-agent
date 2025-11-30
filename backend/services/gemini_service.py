"""
Gemini AI Service
Location: backend/services/gemini_service.py

Handles all AI processing:
- Email categorization
- Action item extraction
- Reply drafting
- Email summarization
"""

import google.generativeai as genai
import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("❌ GEMINI_API_KEY not set in .env file")

genai.configure(api_key=GEMINI_API_KEY)

# Model to use
MODEL = "gemini-2.0-flash"  # Fast model for email processing

# Generation config for consistent responses
GENERATION_CONFIG = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 1024,
}


class GeminiService:
    """
    Gemini AI Service for email processing
    
    Usage:
        service = GeminiService()
        
        # Categorize email
        category = service.categorize_email(email_text)
        
        # Extract actions
        actions = service.extract_action_items(email_text)
        
        # Draft reply
        reply = service.generate_reply(email_text)
        
        # Summarize
        summary = service.summarize_email(email_text)
    """
    
    def __init__(self):
        """Initialize Gemini service"""
        self.model = genai.GenerativeModel(
            MODEL,
            generation_config=GENERATION_CONFIG
        )
        print("✅ Gemini Service initialized")
    
    # ============================================
    # EMAIL CATEGORIZATION
    # ============================================
    
    def categorize_email(self, email_text: str, subject: str = "", sender: str = "") -> Dict[str, Any]:
        """
        Categorize email into: Important, Newsletter, Spam, To-Do
        
        Args:
            email_text: Email body
            subject: Email subject
            sender: Email sender
        
        Returns:
            {
                "category": "Important",
                "confidence": 0.95,
                "reason": "Requires immediate action from manager"
            }
        """
        prompt = f"""Analyze this email and categorize it into ONE of these categories:
- Important: Urgent, requires immediate action, from important contacts
- To-Do: Contains tasks or action items for me
- Newsletter: Promotional, subscription updates, general information
- Spam: Unsolicited, marketing, phishing attempts
- Uncategorized: Doesn't fit other categories

Email Details:
From: {sender}
Subject: {subject}
Body: {email_text[:1000]}  # First 1000 chars

Respond in JSON format ONLY:
{{
    "category": "Important|To-Do|Newsletter|Spam|Uncategorized",
    "confidence": 0.0-1.0,
    "reason": "Brief explanation"
}}

Important: Only respond with valid JSON, no other text."""

        try:
            response = self.model.generate_content(prompt)
            
            # Extract JSON from response
            result_text = response.text.strip()
            
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(result_text)
            
            # Ensure required fields
            if 'category' not in result:
                result['category'] = 'Uncategorized'
            if 'confidence' not in result:
                result['confidence'] = 0.5
            if 'reason' not in result:
                result['reason'] = 'Categorization completed'
            
            return result
        
        except json.JSONDecodeError:
            print(f"⚠️ Failed to parse JSON: {result_text}")
            return {
                "category": "Uncategorized",
                "confidence": 0.3,
                "reason": "Failed to parse response"
            }
        except Exception as e:
            print(f"❌ Error categorizing email: {e}")
            return {
                "category": "Uncategorized",
                "confidence": 0.0,
                "reason": f"Error: {str(e)}"
            }
    
    # ============================================
    # ACTION ITEM EXTRACTION
    # ============================================
    
    def extract_action_items(self, email_text: str, subject: str = "") -> Dict[str, Any]:
        """
        Extract action items and tasks from email
        
        Args:
            email_text: Email body
            subject: Email subject
        
        Returns:
            {
                "has_actions": true,
                "items": [
                    {
                        "task": "Prepare Q4 presentation",
                        "priority": "high",
                        "deadline": "2025-12-05",
                        "owner": "You"
                    }
                ],
                "summary": "Email contains 2 action items"
            }
        """
        prompt = f"""Extract all action items and tasks from this email.

Subject: {subject}
Email Body: {email_text[:1500]}

For each action item, identify:
1. The specific task
2. Priority level (low, medium, high)
3. Estimated deadline (if mentioned, format as YYYY-MM-DD)
4. Who is responsible (You or Other)

Respond in JSON format ONLY:
{{
    "has_actions": true/false,
    "items": [
        {{
            "task": "Specific task description",
            "priority": "high",
            "deadline": "2025-12-05",
            "owner": "You"
        }}
    ],
    "summary": "Brief summary of actions"
}}

Important: Only respond with valid JSON, no other text."""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(result_text)
            
            # Ensure required fields
            if 'items' not in result:
                result['items'] = []
            if 'has_actions' not in result:
                result['has_actions'] = len(result['items']) > 0
            if 'summary' not in result:
                result['summary'] = f"Found {len(result['items'])} action items"
            
            return result
        
        except json.JSONDecodeError:
            print(f"⚠️ Failed to parse JSON: {result_text}")
            return {
                "has_actions": False,
                "items": [],
                "summary": "Failed to parse response"
            }
        except Exception as e:
            print(f"❌ Error extracting actions: {e}")
            return {
                "has_actions": False,
                "items": [],
                "summary": f"Error: {str(e)}"
            }
    
    # ============================================
    # REPLY GENERATION
    # ============================================
    
    def generate_reply(self, email_text: str, subject: str = "", sender: str = "", 
                      tone: str = "professional", custom_prompt: str = "") -> Dict[str, Any]:
        """
        Generate intelligent email reply
        
        Args:
            email_text: Original email body
            subject: Email subject
            sender: Email sender
            tone: professional, casual, formal, friendly
            custom_prompt: Custom instructions for reply
        
        Returns:
            {
                "reply_subject": "Re: Original Subject",
                "reply_body": "Dear [Sender],\n\n...",
                "tone_applied": "professional",
                "suggested_follow_ups": ["Ask about timeline", "Provide status update"]
            }
        """
        tone_instructions = {
            "professional": "Professional, concise, business-appropriate",
            "casual": "Friendly, conversational, relaxed",
            "formal": "Formal, respectful, official tone",
            "friendly": "Warm, personable, approachable"
        }
        
        tone_desc = tone_instructions.get(tone, "professional")
        
        base_prompt = f"""Generate a professional email reply to this email.

From: {sender}
Subject: {subject}
Email Body: {email_text[:1500]}

Tone: {tone_desc}
{f'Additional instructions: {custom_prompt}' if custom_prompt else ''}

Generate a reply that:
1. Addresses the sender appropriately
2. Responds to all main points
3. Is clear and concise
4. Suggests follow-up actions if needed

Respond in JSON format ONLY:
{{
    "reply_subject": "Re: Original Subject",
    "reply_body": "Full email reply text",
    "tone_applied": "{tone}",
    "suggested_follow_ups": ["Action 1", "Action 2"]
}}

Important: Only respond with valid JSON, no other text."""

        try:
            response = self.model.generate_content(base_prompt)
            result_text = response.text.strip()
            
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(result_text)
            
            # Ensure required fields
            if 'reply_subject' not in result:
                result['reply_subject'] = f"Re: {subject}"
            if 'reply_body' not in result:
                result['reply_body'] = "Thank you for your email. I will review and respond shortly."
            if 'tone_applied' not in result:
                result['tone_applied'] = tone
            if 'suggested_follow_ups' not in result:
                result['suggested_follow_ups'] = []
            
            return result
        
        except json.JSONDecodeError:
            print(f"⚠️ Failed to parse JSON: {result_text}")
            return {
                "reply_subject": f"Re: {subject}",
                "reply_body": "Thank you for your email. I will review and respond shortly.",
                "tone_applied": tone,
                "suggested_follow_ups": []
            }
        except Exception as e:
            print(f"❌ Error generating reply: {e}")
            return {
                "reply_subject": f"Re: {subject}",
                "reply_body": f"I acknowledge your email and will respond shortly.",
                "tone_applied": tone,
                "suggested_follow_ups": []
            }
    
    # ============================================
    # EMAIL SUMMARIZATION
    # ============================================
    
    def summarize_email(self, email_text: str, subject: str = "", max_sentences: int = 3) -> Dict[str, Any]:
        """
        Summarize email content
        
        Args:
            email_text: Email body
            subject: Email subject
            max_sentences: Maximum sentences in summary
        
        Returns:
            {
                "summary": "Concise summary",
                "key_points": ["Point 1", "Point 2"],
                "action_required": true/false,
                "sentiment": "positive|neutral|negative"
            }
        """
        prompt = f"""Summarize this email concisely.

Subject: {subject}
Email Body: {email_text[:2000]}

Provide:
1. A summary in {max_sentences} sentences maximum
2. Key points (max 3 bullets)
3. Whether action is required
4. Overall sentiment (positive, neutral, negative)

Respond in JSON format ONLY:
{{
    "summary": "Concise summary in {max_sentences} sentences",
    "key_points": ["Point 1", "Point 2", "Point 3"],
    "action_required": true/false,
    "sentiment": "positive|neutral|negative"
}}

Important: Only respond with valid JSON, no other text."""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(result_text)
            
            # Ensure required fields
            if 'summary' not in result:
                result['summary'] = email_text[:200]
            if 'key_points' not in result:
                result['key_points'] = []
            if 'action_required' not in result:
                result['action_required'] = False
            if 'sentiment' not in result:
                result['sentiment'] = 'neutral'
            
            return result
        
        except json.JSONDecodeError:
            print(f"⚠️ Failed to parse JSON: {result_text}")
            return {
                "summary": email_text[:200],
                "key_points": [],
                "action_required": False,
                "sentiment": "neutral"
            }
        except Exception as e:
            print(f"❌ Error summarizing email: {e}")
            return {
                "summary": email_text[:200],
                "key_points": [],
                "action_required": False,
                "sentiment": "neutral"
            }
    
    # ============================================
    # FULL EMAIL PROCESSING
    # ============================================
    
    def process_full_email(self, email_text: str, subject: str = "", sender: str = "") -> Dict[str, Any]:
        """
        Process email with all operations
        
        Args:
            email_text: Email body
            subject: Email subject
            sender: Email sender
        
        Returns:
            {
                "categorization": {...},
                "actions": {...},
                "summary": {...},
                "reply": {...},
                "processing_time_ms": 5000
            }
        """
        import time
        start_time = time.time()
        
        try:
            result = {
                "categorization": self.categorize_email(email_text, subject, sender),
                "actions": self.extract_action_items(email_text, subject),
                "summary": self.summarize_email(email_text, subject),
                "reply": self.generate_reply(email_text, subject, sender),
                "processing_time_ms": int((time.time() - start_time) * 1000)
            }
            
            return result
        
        except Exception as e:
            print(f"❌ Error in full processing: {e}")
            return {
                "error": str(e),
                "processing_time_ms": int((time.time() - start_time) * 1000)
            }


# ============================================
# TESTING
# ============================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 Testing Gemini Service")
    print("="*60 + "\n")
    
    service = GeminiService()
    
    # Test email
    test_email = """
    Hi Team,
    
    We need to finalize the Q4 budget by end of week. Can you please:
    1. Review the attached spreadsheet
    2. Submit your departmental forecasts
    3. Attend the budget review meeting on Friday at 2 PM
    
    This is critical for our planning process.
    
    Best regards,
    Finance Team
    """
    
    test_subject = "Q4 Budget Finalization - Action Required"
    test_sender = "finance@company.com"
    
    # Test categorization
    print("📍 Testing Categorization...")
    category = service.categorize_email(test_email, test_subject, test_sender)
    print(f"✅ Category: {category['category']} (confidence: {category['confidence']})")
    print(f"   Reason: {category['reason']}\n")
    
    # Test action extraction
    print("📍 Testing Action Extraction...")
    actions = service.extract_action_items(test_email, test_subject)
    print(f"✅ Found {len(actions['items'])} action items")
    for item in actions['items']:
        print(f"   - {item['task']} (Priority: {item['priority']})")
    print()
    
    # Test summarization
    print("📍 Testing Summarization...")
    summary = service.summarize_email(test_email, test_subject)
    print(f"✅ Summary: {summary['summary']}")
    print(f"   Sentiment: {summary['sentiment']}\n")
    
    # Test reply generation
    print("📍 Testing Reply Generation...")
    reply = service.generate_reply(test_email, test_subject, test_sender, tone="professional")
    print(f"✅ Reply Subject: {reply['reply_subject']}")
    print(f"   Reply Preview: {reply['reply_body'][:100]}...\n")
    
    print("="*60)
    print("✅ All tests completed!")
    print("="*60)
