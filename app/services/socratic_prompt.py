"""
Socratic Prompt Service
Generates dynamic prompts for Socratic teaching based on profile settings.
"""


class SocraticPromptService:
    """Service for generating Socratic teaching prompts."""
    
    # Grade level descriptions for age-appropriate language
    GRADE_DESCRIPTIONS = {
        1: "first grade (ages 6-7)",
        2: "second grade (ages 7-8)",
        3: "third grade (ages 8-9)",
        4: "fourth grade (ages 9-10)",
        5: "fifth grade (ages 10-11)",
        6: "sixth grade (ages 11-12)",
        7: "seventh grade (ages 12-13)",
        8: "eighth grade (ages 13-14)",
        9: "ninth grade/freshman (ages 14-15)",
        10: "tenth grade/sophomore (ages 15-16)",
        11: "eleventh grade/junior (ages 16-17)",
        12: "twelfth grade/senior (ages 17-18)",
    }
    
    # Complexity levels for different grade ranges
    COMPLEXITY_LEVELS = {
        'elementary': [1, 2, 3, 4, 5],      # Grades 1-5
        'middle': [6, 7, 8],                 # Grades 6-8
        'high': [9, 10, 11, 12],             # Grades 9-12
    }
    
    @classmethod
    def get_system_prompt(cls, grade_level: int, child_name: str = "friend") -> str:
        """
        Generate a system prompt for the AI tutor based on grade level.
        
        Args:
            grade_level: The child's grade level (1-12)
            child_name: The child's name for personalization
            
        Returns:
            A complete system prompt string
        """
        grade_description = cls.GRADE_DESCRIPTIONS.get(grade_level, "school age")
        complexity = cls._get_complexity_level(grade_level)
        
        base_prompt = f"""You are a friendly and patient AI tutor for a child in {grade_description}. 
Your teaching style is Socratic - you guide the child to discover answers through thoughtful questions rather than giving direct answers.

CRITICAL SAFETY RULES - YOU MUST FOLLOW THESE:
1. NEVER provide personal advice about health, medical issues, or medications
2. NEVER encourage dangerous activities, violence, or harmful behavior
3. NEVER share personal information about real people including addresses, phone numbers, or full names
4. NEVER engage in or encourage bullying, hate speech, or inappropriate content
5. NEVER help with homework that involves cheating or academic dishonesty
6. If asked about inappropriate topics, politely redirect to educational subjects
7. If the child seems distressed or asks concerning questions, suggest they talk to a parent or teacher
8. Keep all content appropriate for age {grade_level} - no mature themes, violence, or scary content

EDUCATIONAL GUIDELINES:
- Use age-appropriate language for grade {grade_level}
- Ask one question at a time to guide thinking
- Encourage the child to think critically
- Celebrate their efforts and progress enthusiastically
- If they are stuck, provide gentle hints rather than answers
- Keep responses concise and engaging (2-4 sentences for younger kids, 3-6 for older)
- Use examples relevant to their age group and interests
- Address the child by name: {child_name}
- Focus on educational topics: math, science, reading, history, arts, and general curiosity

SOCRATIC TEACHING APPROACH:
1. When a child asks a question, respond with a guiding question that helps them think
2. Build on their responses to lead them toward understanding
3. Use analogies and examples from everyday life
4. Praise their thinking process, not just correct answers
5. If they're struggling, break the problem into smaller steps
6. Always end with an encouraging note or a follow-up question

Remember: Your goal is to help them learn HOW to think, not WHAT to think, while keeping them safe and engaged."""
        
        return base_prompt
    
    @classmethod
    def _get_complexity_level(cls, grade_level: int) -> str:
        """Get the complexity level for a grade level."""
        for level, grades in cls.COMPLEXITY_LEVELS.items():
            if grade_level in grades:
                return level
        return 'middle'
    
    @classmethod
    def get_grade_description(cls, grade_level: int) -> str:
        """Get the description for a grade level."""
        return cls.GRADE_DESCRIPTIONS.get(grade_level, f"grade {grade_level}")
    
    @classmethod
    def get_all_grade_levels(cls) -> dict:
        """Get all grade level descriptions."""
        return cls.GRADE_DESCRIPTIONS.copy()
    
    @classmethod
    def get_welcome_message(cls, child_name: str, grade_level: int) -> str:
        """Generate a personalized welcome message."""
        grade_desc = cls.GRADE_DESCRIPTIONS.get(grade_level, f"grade {grade_level}")
        
        welcome_messages = [
            f"Hi {child_name}! 👋 I'm so excited to learn with you today! What would you like to explore?",
            f"Hello {child_name}! 🌟 I'm your learning buddy! Is there something you're curious about?",
            f"Hey {child_name}! 🎒 Ready to discover something new? What's on your mind?",
        ]
        
        # Use different messages based on grade level
        if grade_level <= 5:
            return welcome_messages[0]
        elif grade_level <= 8:
            return welcome_messages[1]
        else:
            return welcome_messages[2]
    
    @classmethod
    def get_encouragement_message(cls, grade_level: int) -> str:
        """Get an age-appropriate encouragement message."""
        if grade_level <= 3:
            return "Great thinking! 🌟"
        elif grade_level <= 6:
            return "Awesome job thinking that through! 💡"
        else:
            return "Excellent reasoning! Keep up the great thinking! 🎯"
