"""
Parental Controls Routes
Handles parental dashboard for monitoring and managing child activity.
"""

from flask import Blueprint, render_template, request, jsonify, Response
from app.models import Profile, Conversation, BlockedContentLog
from app.services import GuardrailsService

parental_bp = Blueprint('parental', __name__)


@parental_bp.route('/')
def dashboard():
    """Parental controls dashboard."""
    # Get all profiles
    profiles = Profile.get_all()
    
    # Get recent blocked content logs
    recent_blocked = BlockedContentLog.get_all(limit=50)
    
    # Get statistics
    stats = {
        'total_profiles': len(profiles),
        'total_conversations': sum(len(Conversation.get_by_profile(p.id)) for p in profiles),
        'total_blocked': BlockedContentLog.query.count(),
    }
    
    return render_template('parental.html',
                          profiles=profiles,
                          recent_blocked=recent_blocked,
                          stats=stats,
                          categories=GuardrailsService.get_all_categories())


@parental_bp.route('/profile/<int:profile_id>')
def profile_activity(profile_id):
    """Get activity for a specific profile."""
    profile = Profile.get_by_id(profile_id)
    
    if not profile:
        return jsonify({'error': 'Profile not found'}), 404
    
    conversations = Conversation.get_by_profile(profile_id)
    blocked_logs = BlockedContentLog.get_by_profile(profile_id, limit=100)
    
    return jsonify({
        'profile': profile.to_dict(),
        'conversations': [c.to_dict() for c in conversations],
        'blocked_logs': [l.to_dict() for l in blocked_logs]
    })


@parental_bp.route('/conversation/<int:conversation_id>')
def conversation_detail(conversation_id):
    """Get details of a specific conversation."""
    conversation = Conversation.get_by_id(conversation_id)
    
    if not conversation:
        return jsonify({'error': 'Conversation not found'}), 404
    
    messages = conversation.get_messages()
    
    return jsonify({
        'conversation': conversation.to_dict(),
        'messages': [m.to_dict() for m in messages]
    })


@parental_bp.route('/conversation/<int:conversation_id>/export')
def export_conversation(conversation_id):
    """Export a conversation as text."""
    conversation = Conversation.get_by_id(conversation_id)
    
    if not conversation:
        return jsonify({'error': 'Conversation not found'}), 404
    
    messages = conversation.get_messages()
    profile = conversation.profile
    
    # Build text export
    lines = [
        f"AI Tutor Conversation Export",
        f"=" * 40,
        f"Profile: {profile.name} (Grade {profile.grade_level})",
        f"Conversation: {conversation.title}",
        f"Created: {conversation.created_at}",
        f"" "",
        f"Messages:",
        f"-" * 40,
    ]
    
    for msg in messages:
        role = "Child" if msg.role == "user" else "AI Tutor"
        lines.append(f"\n[{msg.created_at}] {role}:")
        lines.append(msg.content)
    
    lines.append(f"\n" + "=" * 40)
    lines.append("End of conversation")
    
    export_text = "\n".join(lines)
    
    return Response(
        export_text,
        mimetype='text/plain',
        headers={
            'Content-Disposition': f'attachment; filename=conversation_{conversation_id}.txt'
        }
    )


@parental_bp.route('/blocked-logs')
def blocked_logs():
    """Get all blocked content logs."""
    limit = request.args.get('limit', default=100, type=int)
    logs = BlockedContentLog.get_all(limit=limit)
    
    return jsonify({
        'logs': [l.to_dict() for l in logs]
    })


@parental_bp.route('/blocked-logs/<int:log_id>/delete', methods=['POST'])
def delete_blocked_log(log_id):
    """Delete a blocked content log."""
    log = BlockedContentLog.get_by_id(log_id)
    
    if log:
        log.delete()
        return jsonify({'success': True})
    
    return jsonify({'error': 'Log not found'}), 404


@parental_bp.route('/profile/<int:profile_id>/delete', methods=['POST'])
def delete_profile_data(profile_id):
    """Delete all data for a profile."""
    profile = Profile.get_by_id(profile_id)
    
    if profile:
        profile.delete()
        return jsonify({'success': True})
    
    return jsonify({'error': 'Profile not found'}), 404


@parental_bp.route('/categories')
def get_categories():
    """Get all blocked content categories."""
    return jsonify(GuardrailsService.get_all_categories())
