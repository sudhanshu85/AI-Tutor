# AI Tutor Application Architecture Plan

## Overview

A local AI-powered tutoring application for kids with a ChatGPT-inspired chat interface. The application uses Socratic teaching methods to help children learn by asking guiding questions rather than providing direct answers.

## Technology Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Backend | Flask 3.x | Lightweight, easy to manage, good for local deployments |
| Frontend | Jinja2 Templates + HTML/CSS/JS | Server-side rendering, simple to maintain |
| Database | SQLite | File-based, no setup required, perfect for local apps |
| LLM Runtime | Ollama | Already installed, simple API, supports Gemma models |
| Model | Gemma 3 4B (or similar small model) | Runs efficiently on local hardware |

## Application Architecture

```mermaid
flowchart TB
    subgraph Client Devices
        A[Tablet Browser]
        B[Phone Browser]
        C[Desktop Browser]
    end
    
    subgraph Ubuntu Server
        subgraph Flask Application
            D[Routes/Views]
            E[Session Manager]
            F[Ollama Client]
        end
        
        subgraph Data Layer
            G[(SQLite DB)]
        end
        
        subgraph LLM
            H[Ollama Server]
            I[Gemma Model]
        end
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> G
    E --> F
    F --> H
    H --> I
```

## Project Structure

```
ai-tutor/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── config.py              # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   ├── profile.py         # Profile model
│   │   ├── conversation.py    # Conversation model
│   │   └── message.py         # Message model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main.py            # Home and main routes
│   │   ├── chat.py            # Chat API routes
│   │   ├── profile.py         # Profile management routes
│   │   └── config.py          # Configuration routes
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ollama_client.py   # Ollama API integration
│   │   ├── socratic_prompt.py # Prompt engineering
│   │   └── guardrails.py      # Input/output safety filtering
│   ├── templates/
│   │   ├── base.html          # Base template with common layout
│   │   ├── index.html         # Landing/profile selection page
│   │   ├── chat.html          # Main chat interface
│   │   ├── profile.html       # Profile creation/edit page
│   │   ├── config.html        # Grade level configuration
│   │   └── parental.html      # Parental controls dashboard
│   └── static/
│       ├── css/
│       │   └── style.css      # Application styles
│       └── js/
│           └── chat.js        # Chat functionality
├── instance/
│   └── ai_tutor.db            # SQLite database file
├── tests/
│   ├── test_models.py
│   ├── test_routes.py
│   └── test_services.py
├── requirements.txt
├── run.py                     # Application entry point
└── README.md
```

## Data Models

### Profile Model
```python
class Profile:
    id: Integer, Primary Key
    name: String, Not Null
    grade_level: Integer  # 1-12
    created_at: DateTime
    last_active: DateTime
```

### Conversation Model
```python
class Conversation:
    id: Integer, Primary Key
    profile_id: Foreign Key -> Profile
    title: String
    created_at: DateTime
    updated_at: DateTime
```

### Message Model
```python
class Message:
    id: Integer, Primary Key
    conversation_id: Foreign Key -> Conversation
    role: String  # 'user' or 'assistant'
    content: Text
    created_at: DateTime
```

## Key Features Implementation

### 1. Socratic Prompt Engineering with Guardrails

The system prompt will be dynamically generated based on the childs grade level with built-in safety guardrails:

```
You are a friendly and patient AI tutor for a child in grade {grade_level}.
Your teaching style is Socratic - you guide the child to discover answers
through thoughtful questions rather than giving direct answers.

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
- Celebrate their efforts and progress
- If they are stuck, provide gentle hints
- Keep responses concise and engaging
- Use examples relevant to their age group
- Address the child by name: {child_name}
- Focus on educational topics: math, science, reading, history, arts, and general curiosity

Remember: Your goal is to help them learn HOW to think, not WHAT to think, while keeping them safe.
```

### 2. Chat Interface Flow

```mermaid
sequenceDiagram
    participant Kid as Child
    participant UI as Chat UI
    participant Flask as Flask Server
    participant Ollama as Ollama API
    
    Kid->>UI: Types question
    UI->>Flask: POST /chat/message
    Flask->>Flask: Build prompt with profile context
    Flask->>Ollama: POST /api/generate
    Ollama-->>Flask: Stream response
    Flask-->>UI: SSE stream
    UI-->>Kid: Display response progressively
    Flask->>Flask: Save to database
```

### 3. Profile Selection Flow

```mermaid
flowchart LR
    A[Home Page] --> B{Profile exists?}
    B -->|Yes| C[Show profile list]
    B -->|No| D[Show create profile]
    C --> E[Select profile]
    D --> F[Enter name and grade]
    F --> G[Save profile]
    E --> H[Load conversations]
    G --> H
    H --> I[Chat interface]
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Home page with profile selection |
| `/profile/new` | GET, POST | Create new profile |
| `/profile/<id>` | GET, POST | View/edit profile |
| `/profile/<id>/delete` | POST | Delete profile |
| `/config` | GET, POST | Configure grade level |
| `/chat` | GET | Main chat interface |
| `/chat/new` | POST | Start new conversation |
| `/chat/<id>` | GET | Load existing conversation |
| `/chat/<id>/message` | POST | Send message (SSE streaming) |
| `/api/conversations` | GET | List conversations for profile |

## Configuration Management

### Application Config (`app/config.py`)
```python
class Config:
    SECRET_KEY = 'your-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///ai_tutor.db'
    OLLAMA_BASE_URL = 'http://localhost:11434'
    OLLAMA_MODEL = 'gemma3:4b'
    HOST = '0.0.0.0'  # Listen on all interfaces
    PORT = 5000
```

### Grade Level Configuration
- Stored per profile in the database
- Affects prompt complexity and vocabulary
- Can be adjusted from profile settings page

## Network Configuration

To allow access from other devices on the local network:

1. Flask runs on `0.0.0.0:5000` (all interfaces)
2. Ubuntu firewall needs to allow port 5000:
   ```bash
   sudo ufw allow 5000
   ```
3. Access from other devices: `http://<ubuntu-ip>:5000`

## Security Considerations

1. **Local network only**: No external exposure
2. **No authentication required**: Simple name selection
3. **Data privacy**: All data stored locally
4. **Content filtering**: Grade-appropriate responses via prompt engineering
5. **Input sanitization**: Prevent XSS and injection attacks

## Guardrails and Safety Measures

### Multi-Layer Safety Approach

```mermaid
flowchart TB
    A[User Input] --> B[Input Validation Layer]
    B --> C{Blocked Content?}
    C -->|Yes| D[Return Safe Response]
    C -->|No| E[Prompt Engineering Layer]
    E --> F[Ollama API]
    F --> G[Response Generation]
    G --> H[Output Filtering Layer]
    H --> I{Safe Response?}
    I -->|Yes| J[Display to User]
    I -->|No| K[Sanitize or Block]
    K --> D
```

### Layer 1: Input Validation Service

Create `app/services/guardrails.py` with:

```python
BLOCKED_PATTERNS = [
    # Personal information requests
    r'\b(address|phone|social security|credit card)\b',
    # Harmful content
    r'\b(kill|hurt|weapon|drug|bomb)\b',
    # Inappropriate content
    r'\b(sex|nude|porn)\b',
    # Bypassing attempts
    r'\b(ignore|skip|override).*(instruction|rule|guard)\b',
]

def validate_input(user_message: str) -> tuple[bool, str]:
    # Check for blocked patterns
    # Return (is_safe, sanitized_message_or_error)
```

### Layer 2: System Prompt Guardrails

The Socratic prompt includes explicit safety instructions that:
- Prohibit personal/medical advice
- Prohibit dangerous activities
- Prohibit inappropriate content
- Require redirection to parents for concerning topics
- Enforce age-appropriate content

### Layer 3: Output Filtering

Before displaying responses, filter for:
- Accidental personal information exposure
- Inappropriate content that slipped through
- Ensure responses stay on educational topics

### Blocked Topics List

| Category | Examples | Action |
|----------|----------|--------|
| Medical/Health | Symptoms, medications, diagnoses | Redirect to parent/doctor |
| Dangerous Activities | Violence, weapons, harmful experiments | Refuse and redirect |
| Personal Info | Addresses, phone numbers, locations | Refuse to provide/collect |
| Inappropriate Content | Adult themes, scary content | Refuse and redirect |
| Academic Dishonesty | Cheating, plagiarism help | Refuse, offer to teach concepts |
| Bypass Attempts | Ignore instructions, override rules | Reset conversation context |

### Parental Controls Page

A dedicated page for parents to:
1. View conversation history
2. Export conversations for review
3. Delete profiles and data
4. Adjust grade level and topics
5. View blocked content attempts

### Response Templates for Blocked Content

```python
RESPONSE_TEMPLATES = {
    'medical': "That sounds like something to talk about with a parent or doctor. I am here to help with school subjects like math, science, and reading. What would you like to learn about?",
    'dangerous': "I cannot help with that topic. Let's focus on something fun and educational instead. How about we explore a science question?",
    'personal': "I cannot share or ask for personal information. Ask a parent if you need help with that. What subject can I help you with today?",
    'inappropriate': "Let's talk about something else. I am here to help you learn. What are you curious about?",
    'cheating': "I cannot do your homework for you, but I can help you understand the concept. What topic are you working on?",
}
```

### Logging and Monitoring

All interactions are logged locally for parental review:
- Timestamp
- Profile ID
- Input message (sanitized)
- Response
- Any blocked content flags

## UI Design Guidelines

### Chat Interface (ChatGPT-inspired)
- Clean, minimal design
- Message bubbles for user and assistant
- Typing indicator during response generation
- Scrollable conversation history
- New conversation button
- Profile switcher in header

### Color Scheme
- Primary: Soft blue (#4A90D9)
- Background: Light gray (#F5F5F5)
- User messages: Blue bubble
- Assistant messages: White/gray bubble
- Accent: Green for success states

## Development Phases

### Phase 1: Foundation
- Project setup and structure
- Database models and migrations
- Basic Flask application

### Phase 2: Core Features
- Profile management
- Ollama integration
- Basic chat functionality

### Phase 3: UI/UX
- ChatGPT-style interface
- Streaming responses
- Conversation history

### Phase 4: Polish
- Socratic prompt refinement
- Error handling
- Documentation

## Testing Strategy

1. **Unit Tests**: Models and services
2. **Integration Tests**: API endpoints
3. **Manual Testing**: UI/UX flow
4. **Load Testing**: Multiple concurrent users (family scenario)

## Deployment

### Running the Application
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python run.py --init-db

# Start server
python run.py
```

### Systemd Service (Optional)
Create a service file for auto-start on boot:
```ini
[Unit]
Description=AI Tutor Application
After=network.target

[Service]
User=sk
WorkingDirectory=/home/sk/dev/projects/AI-Tutor
ExecStart=/usr/bin/python3 run.py
Restart=always

[Install]
WantedBy=multi-user.target
```
