# AI Tutor

A safe, local AI-powered tutoring application for kids with a ChatGPT-inspired chat interface. The application uses Socratic teaching methods to help children learn by asking guiding questions rather than providing direct answers.

## Features

- 🎓 **Grade-Level Personalization**: Tailored responses based on child's grade level (1-12)
- 🏛️ **Socratic Teaching Method**: Guides children to discover answers through thoughtful questions
- 🛡️ **Multi-Layer Safety Guardrails**: Input validation, prompt engineering, and output filtering
- 👤 **Profile Management**: Multiple kids can have their own profiles
- 💬 **Conversation History**: Save and resume conversations
- 📊 **Parental Controls Dashboard**: Monitor activity and blocked content attempts
- 🌐 **Local Network Access**: Kids can connect from other devices on WiFi

## Requirements

- Python 3.8+
- Ollama (with a model like Gemma 3 4B)
- Ubuntu Desktop (or any Linux/macOS/Windows system)

## Installation

### 1. Clone or Download

```bash
cd /home/sk/dev/projects/AI-Tutor
```

### 2. Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and Setup Ollama

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.com/install.sh | sh

# Pull the Gemma model (or your preferred model)
ollama pull gemma3:4b
```

### 5. Initialize Database

```bash
python run.py --init-db
```

## Running the Application

### Start the Server

```bash
python run.py
```

The application will be available at:
- **Local**: http://localhost:5000
- **Network**: http://<your-ip-address>:5000

### Command Line Options

```bash
python run.py --help

# Options:
#   --init-db    Initialize the database
#   --host       Host to bind to (default: 0.0.0.0)
#   --port       Port to bind to (default: 5000)
#   --debug      Enable debug mode
```

## Network Access for Kids

To allow kids to connect from other devices on your WiFi:

1. **Find your IP address**:
   ```bash
   ip addr show | grep "inet " | grep -v 127.0.0.1
   ```

2. **Open firewall port** (if needed):
   ```bash
   sudo ufw allow 5000
   ```

3. **Kids can access**: `http://<your-ip-address>:5000`

## Usage

### For Kids

1. Open the app in a browser
2. Select an existing profile or create a new one
3. Enter your name and grade level
4. Start asking questions!

### For Parents

1. Access the **Parental Controls** link in the footer
2. View all profiles and their conversations
3. Monitor blocked content attempts
4. Export conversations for review
5. Delete profiles if needed

## Safety Features

### Multi-Layer Guardrails

1. **Input Validation**: Blocks harmful content before it reaches the AI
2. **Prompt Engineering**: System instructions enforce safe, educational responses
3. **Output Filtering**: Filters any inappropriate content that might slip through

### Blocked Categories

| Category | Examples | Action |
|----------|----------|--------|
| Medical/Health | Symptoms, medications | Redirect to parent/doctor |
| Dangerous Activities | Violence, weapons | Refuse and redirect |
| Personal Info | Addresses, phone numbers | Refuse to provide/collect |
| Inappropriate Content | Adult themes | Refuse and redirect |
| Academic Dishonesty | Cheating, plagiarism | Offer to teach concepts |
| Bypass Attempts | Ignore instructions | Reset conversation |

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
HOST=0.0.0.0
PORT=5000
```

### Changing the Model

Edit `.env` or `app/config.py`:

```python
OLLAMA_MODEL = 'gemma3:4b'  # Change to your preferred model
```

## Project Structure

```
ai-tutor/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── config.py              # Configuration settings
│   ├── models/                # Database models
│   │   ├── profile.py
│   │   ├── conversation.py
│   │   ├── message.py
│   │   └── blocked_content_log.py
│   ├── routes/                # URL routes
│   │   ├── main.py
│   │   ├── chat.py
│   │   ├── profile.py
│   │   └── parental.py
│   ├── services/              # Business logic
│   │   ├── guardrails.py      # Safety filtering
│   │   ├── socratic_prompt.py # Prompt engineering
│   │   └── ollama_client.py   # LLM integration
│   ├── templates/             # HTML templates
│   └── static/                # CSS, JS, images
├── instance/                  # SQLite database
├── requirements.txt
├── run.py                     # Entry point
└── README.md
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Home page with profile selection |
| `/profile/new` | GET, POST | Create new profile |
| `/profile/<id>` | GET, POST | View/edit profile |
| `/chat` | GET | Main chat interface |
| `/chat/new` | POST | Start new conversation |
| `/chat/<id>/message` | POST | Send message (streaming) |
| `/parental` | GET | Parental controls dashboard |

## Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama service
ollama serve
```

### Database Issues

```bash
# Reinitialize database
rm instance/ai_tutor.db
python run.py --init-db
```

### Port Already in Use

```bash
# Find and kill process using port 5000
lsof -i :5000
kill -9 <PID>
```

## License

This project is for personal, educational use.

## Contributing

This is a personal project for your kids. Feel free to modify and extend it as needed!
