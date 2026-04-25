"""
Chat Routes
Handles chat interface and message processing.
"""

from flask import Blueprint, render_template, request, session, Response, jsonify, current_app
import re
import json
import time
import logging
from app.models import Profile, Conversation, Message, BlockedContentLog
from app.services import GuardrailsService, OllamaClient, SocraticPromptService

logger = logging.getLogger(__name__)

chat_bp = Blueprint('chat', __name__)


def get_current_profile():
    """Get the current profile from session."""
    profile_id = session.get('profile_id')
    if profile_id:
        return Profile.get_by_id(profile_id)
    return None


@chat_bp.route('/')
def chat():
    """Main chat interface."""
    profile = get_current_profile()

    if not profile:
        return render_template('chat.html', profile=None, conversations=[])

    # Get conversations for this profile
    conversations = Conversation.get_by_profile(profile.id)

    # Get welcome message
    welcome_message = SocraticPromptService.get_welcome_message(
        profile.name, profile.grade_level
    )

    return render_template('chat.html',
        profile=profile,
        conversations=conversations,
        welcome_message=welcome_message)


@chat_bp.route('/new', methods=['POST'])
def new_conversation():
    """Start a new conversation."""
    profile = get_current_profile()

    if not profile:
        return jsonify({'error': 'No profile selected'}), 400

    # Create new conversation
    conversation = Conversation.create(profile.id)

    return jsonify({
        'conversation_id': conversation.id,
        'title': conversation.title
    })


@chat_bp.route('/<int:conversation_id>')
def get_conversation(conversation_id):
    """Get a specific conversation with messages."""
    profile = get_current_profile()

    if not profile:
        return jsonify({'error': 'No profile selected'}), 400

    conversation = Conversation.get_by_id(conversation_id)

    if not conversation or conversation.profile_id != profile.id:
        return jsonify({'error': 'Conversation not found'}), 404

    messages = conversation.get_messages()

    return jsonify({
        'conversation': conversation.to_dict(),
        'messages': [m.to_dict() for m in messages]
    })


@chat_bp.route('/<int:conversation_id>/message', methods=['POST'])
def send_message(conversation_id):
    """Send a message and get AI response (streaming with tracing)."""
    profile = get_current_profile()

    if not profile:
        return jsonify({'error': 'No profile selected'}), 400

    conversation = Conversation.get_by_id(conversation_id)

    if not conversation or conversation.profile_id != profile.id:
        return jsonify({'error': 'Conversation not found'}), 404

    data = request.get_json()
    user_message = data.get('message', '').strip()

    if not user_message:
        return jsonify({'error': 'Message cannot be empty'}), 400

    # Validate input with guardrails (without logging - we'll log after)
    user_message_lower = user_message.lower().strip()
    is_safe = True
    result = None
    category = None

    # Check each category for blocked patterns
    for cat, patterns in GuardrailsService.BLOCKED_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, user_message_lower, re.IGNORECASE):
                is_safe = False
                category = cat
                result = GuardrailsService.RESPONSE_TEMPLATES[cat]
                break
        if not is_safe:
            break

    if not is_safe:
        # Log the blocked content (inside request context)
        BlockedContentLog.create(
            profile_id=profile.id,
            category=category,
            original_input=user_message,
            conversation_id=conversation_id
        )
        # Return the safe response template as a tracing event
        # Capture necessary data for the generator
        blocked_category = category
        blocked_result = result
        _app = current_app._get_current_object()
        
        def blocked_response():
            # Push app context for any potential DB operations
            with _app.app_context():
                event = {
                    'type': 'blocked',
                    'message': 'Message blocked by safety filter',
                    'timestamp': time.time(),
                    'data': {'category': blocked_category, 'response': blocked_result}
                }
                yield json.dumps(event) + '\n'
                yield json.dumps({'type': 'content', 'message': blocked_result, 'timestamp': time.time()}) + '\n'
                yield json.dumps({'type': 'done', 'message': 'Processing complete', 'timestamp': time.time()}) + '\n'
        
        return Response(blocked_response(), mimetype='application/x-ndjson')

    # Save user message
    Message.create(conversation_id, 'user', user_message)

    # Get conversation history for context
    history_messages = conversation.get_messages(limit=20)
    conversation_history = [
        {'role': msg.role, 'content': msg.content}
        for msg in history_messages[:-1]  # Exclude the message we just added
    ]

    # Generate system prompt
    system_prompt = SocraticPromptService.get_system_prompt(
        profile.grade_level, profile.name
    )

    # Create Ollama client and generate response
    ollama = OllamaClient()

    # Capture necessary data while we're still inside the request context.
    # We need to capture the app context for DB operations later.
    _app = current_app._get_current_object()
    
    # Capture profile and conversation data that will be needed in the generator
    profile_data = {
        'id': profile.id,
        'name': profile.name,
        'grade_level': profile.grade_level
    }
    conversation_data = {
        'id': conversation.id,
        'profile_id': conversation.profile_id,
        'title': conversation.title
    }
    user_message_text = user_message
    conversation_id_val = conversation_id
    
    def generate_response():
        """Generator function for streaming response with tracing events."""
        full_response = ""
    
        def emit_event(event_type, message, data=None):
            """Emit a tracing event as JSON."""
            event = {
                'type': event_type,
                'message': message,
                'timestamp': time.time(),
                'data': data or {}
            }
            return json.dumps(event) + '\n'
    
        # Push an application context for the entire generator execution
        # This ensures DB operations work correctly during streaming
        with _app.app_context():
            try:
                # Re-get the profile and conversation within the app context
                profile = Profile.get_by_id(profile_data['id'])
                conversation = Conversation.get_by_id(conversation_id_val)
    
                # Get conversation history for context
                history_messages = conversation.get_messages(limit=20)
                conversation_history = [
                    {'role': msg.role, 'content': msg.content}
                    for msg in history_messages[:-1] # Exclude the message we just added
                ]
    
                # Generate system prompt
                system_prompt = SocraticPromptService.get_system_prompt(
                    profile.grade_level, profile.name
                )
    
                # Create Ollama client and generate response
                ollama = OllamaClient()
    
                # Emit tracing events for each step
                yield emit_event('trace', 'Validating message with safety filters...')
                time.sleep(0.05) # Small delay to show the event
    
                yield emit_event('trace', 'Loading conversation context...', {
                    'history_count': len(conversation_history)
                })
                time.sleep(0.05)
    
                yield emit_event('trace', 'Building personalized system prompt...', {
                    'grade_level': profile.grade_level,
                    'name': profile.name
                })
                time.sleep(0.05)
    
                yield emit_event('trace', 'Connecting to AI model (Ollama)...', {
                    'model': ollama.model
                })
                time.sleep(0.05)
    
                yield emit_event('trace', 'Generating response...')
    
                chunk_count = 0
                for chunk in ollama.generate(
                    prompt=user_message_text,
                    system_prompt=system_prompt,
                    conversation_history=conversation_history,
                    stream=True
                ):
                    full_response += chunk
                    chunk_count += 1
                    # Emit content events
                    yield emit_event('content', chunk)
    
                yield emit_event('trace', 'Response complete!', {
                    'total_chunks': chunk_count,
                    'response_length': len(full_response)
                })
    
                # Filter and save the response (already in app context)
                is_safe, filtered_response = GuardrailsService.filter_output(full_response)
                Message.create(conversation_id_val, 'assistant', filtered_response)
    
                # Update conversation title if it's the first exchange
                if len(history_messages) <= 1:
                    # Generate a title from the first user message
                    title = user_message_text[:50] + ('...' if len(user_message_text) > 50 else '')
                    conversation.update_title(title)
    
                yield emit_event('done', 'Processing complete')
    
            except Exception as e:
                logger.error(f"[GENERATOR] Exception in generator: {e}", exc_info=True)
                yield emit_event('error', f"Error: {str(e)}")
    
    return Response(
        generate_response(),
        mimetype='application/x-ndjson'
    )


@chat_bp.route('/<int:conversation_id>/delete', methods=['POST'])
def delete_conversation(conversation_id):
    """Delete a conversation."""
    profile = get_current_profile()

    if not profile:
        return jsonify({'error': 'No profile selected'}), 400

    conversation = Conversation.get_by_id(conversation_id)

    if not conversation or conversation.profile_id != profile.id:
        return jsonify({'error': 'Conversation not found'}), 404

    conversation.delete()

    return jsonify({'success': True})


@chat_bp.route('/list')
def list_conversations():
    """List all conversations for the current profile."""
    profile = get_current_profile()

    if not profile:
        return jsonify({'error': 'No profile selected'}), 400

    conversations = Conversation.get_by_profile(profile.id)

    return jsonify({
        'conversations': [c.to_dict() for c in conversations]
    })
