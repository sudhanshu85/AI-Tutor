"""
Stats Routes
Handles session time tracking and statistics display.
"""

from flask import Blueprint, render_template, request, session, jsonify
from app.models import Profile, SessionTime

stats_bp = Blueprint('stats', __name__)


def get_current_profile():
    """Get the current profile from session."""
    profile_id = session.get('profile_id')
    if profile_id:
        return Profile.get_by_id(profile_id)
    return None


@stats_bp.route('/session/start', methods=['POST'])
def start_session():
    """Start a new learning session."""
    profile = get_current_profile()
    
    if not profile:
        return jsonify({'error': 'No profile selected'}), 400
    
    # Check if there's already an active session
    active = SessionTime.get_active_session(profile.id)
    if active:
        return jsonify({
            'session_id': active.id,
            'session_start': active.session_start.isoformat() if active.session_start else None,
            'message': 'Session already active'
        })
    
    # Start new session
    session_time = SessionTime.start_session(profile.id)
    
    return jsonify({
        'session_id': session_time.id,
        'session_start': session_time.session_start.isoformat() if session_time.session_start else None
    })


@stats_bp.route('/session/end', methods=['POST'])
def end_session():
    """End the current learning session."""
    profile = get_current_profile()
    
    if not profile:
        return jsonify({'error': 'No profile selected'}), 400
    
    # Get active session
    active = SessionTime.get_active_session(profile.id)
    if not active:
        return jsonify({'error': 'No active session'}), 404
    
    # End session
    duration = active.end_session()
    
    return jsonify({
        'session_id': active.id,
        'duration_seconds': duration,
        'message': 'Session ended successfully'
    })


@stats_bp.route('/session/heartbeat', methods=['POST'])
def session_heartbeat():
    """Update session activity (for keeping track of active sessions)."""
    profile = get_current_profile()
    
    if not profile:
        return jsonify({'error': 'No profile selected'}), 400
    
    # Get active session
    active = SessionTime.get_active_session(profile.id)
    if not active:
        # Auto-start a new session
        active = SessionTime.start_session(profile.id)
    
    return jsonify({
        'session_id': active.id,
        'session_start': active.session_start.isoformat() if active.session_start else None,
        'status': 'active'
    })


@stats_bp.route('/stats')
def get_stats():
    """Get time statistics for the current profile."""
    profile = get_current_profile()
    
    if not profile:
        return jsonify({'error': 'No profile selected'}), 400
    
    stats = SessionTime.get_time_stats(profile.id)
    
    # Get active session info
    active = SessionTime.get_active_session(profile.id)
    if active:
        from datetime import datetime
        current_duration = (datetime.utcnow() - active.session_start).total_seconds()
        stats['current_session'] = int(current_duration)
    else:
        stats['current_session'] = 0
    
    return jsonify(stats)


@stats_bp.route('/stats/daily')
def get_daily_stats():
    """Get daily time statistics for the current profile."""
    profile = get_current_profile()
    
    if not profile:
        return jsonify({'error': 'No profile selected'}), 400
    
    days = request.args.get('days', 30, type=int)
    daily_stats = SessionTime.get_daily_stats(profile.id, days=days)
    
    return jsonify({
        'daily_stats': daily_stats
    })


@stats_bp.route('/dashboard')
def dashboard():
    """Display learning statistics dashboard."""
    profile = get_current_profile()
    
    if not profile:
        return render_template('stats.html', profile=None)
    
    stats = SessionTime.get_time_stats(profile.id)
    daily_stats = SessionTime.get_daily_stats(profile.id, days=30)
    
    return render_template('stats.html',
        profile=profile,
        stats=stats,
        daily_stats=daily_stats)
