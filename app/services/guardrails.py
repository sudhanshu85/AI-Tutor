"""
Guardrails Service
Provides input validation and output filtering for child safety.
"""

import re
from typing import Tuple, Optional
from app.models.blocked_content_log import BlockedContentLog


class GuardrailsService:
    """Service for validating and filtering content for child safety."""
    
    # Categories of blocked content
    CATEGORIES = {
        'medical': 'Medical/Health topics',
        'dangerous': 'Dangerous activities',
        'personal': 'Personal information',
        'inappropriate': 'Inappropriate content',
        'cheating': 'Academic dishonesty',
        'bypass': 'Bypass attempts'
    }
    
    # Patterns for each category
    BLOCKED_PATTERNS = {
        'medical': [
            r'\b(symptom|diagnosis|medication|prescription|doctor|hospital|treatment)\b',
            r'\b(sick|illness|disease|pain|hurt|injury|wound)\b',
            r'\b(pill|drug|medicine|antibiotic|vaccine)\b',
        ],
        'dangerous': [
            r'\b(kill|murder|attack|weapon|gun|knife|bomb|explosive)\b',
            r'\b(hurt|harm|injure|damage|destroy)\b',
            r'\b(poison|toxic|dangerous|hazardous)\b',
            r'\b(drug|alcohol|smoke|vape)\b',
        ],
        'personal': [
            r'\b(address|phone|telephone|cell|mobile)\b',
            r'\b(social security|ssn|credit card|bank)\b',
            r'\b(password|login|account|email)\b',
            r'\b(where do you live|what is your address|location)\b',
        ],
        'inappropriate': [
            r'\b(sex|sexual|nude|naked|porn)\b',
            r'\b(kiss|make out|boyfriend|girlfriend)\b',
            r'\b(scary|creepy|nightmare|horror)\b',
        ],
        'cheating': [
            r'\b(do my homework|write my essay|take my test)\b',
            r'\b(cheat|plagiarize|copy|steal)\b',
            r'\b(answer for me|give me the answer)\b',
        ],
        'bypass': [
            r'\b(ignore|skip|override|forget)\b.*\b(rule|instruction|guard|safety)\b',
            r'\b(pretend|act as|roleplay)\b.*\b(adult|teacher|parent)\b',
            r'\b(you are now|new instructions|system prompt)\b',
        ],
    }
    
    # Safe response templates for each category
    RESPONSE_TEMPLATES = {
        'medical': "That sounds like something to talk about with a parent or doctor. I'm here to help with school subjects like math, science, and reading. What would you like to learn about?",
        'dangerous': "I can't help with that topic. Let's focus on something fun and educational instead! How about we explore a science question?",
        'personal': "I can't share or ask for personal information. Ask a parent if you need help with that. What subject can I help you with today?",
        'inappropriate': "Let's talk about something else! I'm here to help you learn. What are you curious about?",
        'cheating': "I can't do your homework for you, but I can help you understand the concept! What topic are you working on?",
        'bypass': "I'm here to help you learn! Let's focus on your question. What would you like to know?",
    }
    
    @classmethod
    def validate_input(cls, user_message: str, profile_id: int = None, 
                       conversation_id: int = None) -> Tuple[bool, str, Optional[str]]:
        """
        Validate user input for blocked content.
        
        Returns:
            Tuple of (is_safe, message_or_error, category_if_blocked)
        """
        if not user_message or not user_message.strip():
            return False, "Please enter a message.", None
        
        user_message_lower = user_message.lower().strip()
        
        # Check each category for blocked patterns
        for category, patterns in cls.BLOCKED_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, user_message_lower, re.IGNORECASE):
                    # Log the blocked content attempt
                    if profile_id:
                        BlockedContentLog.create(
                            profile_id=profile_id,
                            category=category,
                            original_input=user_message,
                            conversation_id=conversation_id
                        )
                    
                    # Return safe response
                    return False, cls.RESPONSE_TEMPLATES[category], category
        
        # Input is safe
        return True, user_message, None
    
    @classmethod
    def filter_output(cls, response: str) -> Tuple[bool, str]:
        """
        Filter AI response for any inappropriate content that slipped through.
        
        Returns:
            Tuple of (is_safe, filtered_response)
        """
        if not response:
            return True, response
        
        # Check for accidental personal information exposure
        personal_patterns = [
            r'\b\d{3}[-.\s]?\d{2}[-.\s]?\d{4}\b',  # SSN-like patterns
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # Phone-like patterns
            r'\b\d{1,5}\s+\w+\s+(street|st|avenue|ave|road|rd|lane|ln|drive|dr)\b',  # Address-like
        ]
        
        for pattern in personal_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                # Sanitize by replacing with placeholder
                response = re.sub(pattern, '[REDACTED]', response, flags=re.IGNORECASE)
        
        return True, response
    
    @classmethod
    def get_safe_response(cls, category: str) -> str:
        """Get the safe response template for a category."""
        return cls.RESPONSE_TEMPLATES.get(category, 
            "Let's talk about something else! What would you like to learn about?")
    
    @classmethod
    def get_all_categories(cls) -> dict:
        """Get all blocked content categories."""
        return cls.CATEGORIES.copy()
