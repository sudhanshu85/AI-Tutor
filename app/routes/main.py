"""
Main Routes
Handles home page and general navigation.
"""

from flask import Blueprint, render_template, session, redirect, url_for
from app.models import Profile

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page - profile selection."""
    # Get all profiles for selection
    profiles = Profile.get_all()
    
    # Check if a profile is already selected in session
    current_profile_id = session.get('profile_id')
    current_profile = None
    
    if current_profile_id:
        current_profile = Profile.get_by_id(current_profile_id)
    
    return render_template('index.html', 
                          profiles=profiles, 
                          current_profile=current_profile)


@main_bp.route('/select_profile/<int:profile_id>')
def select_profile(profile_id):
    """Select a profile and redirect to chat."""
    profile = Profile.get_by_id(profile_id)
    
    if profile:
        session['profile_id'] = profile.id
        session['profile_name'] = profile.name
        session['grade_level'] = profile.grade_level
        profile.update_last_active()
        return redirect(url_for('chat.chat'))
    
    return redirect(url_for('main.index'))


@main_bp.route('/clear_profile')
def clear_profile():
    """Clear the current profile from session."""
    session.pop('profile_id', None)
    session.pop('profile_name', None)
    session.pop('grade_level', None)
    return redirect(url_for('main.index'))


@main_bp.route('/health')
def health():
    """Health check endpoint."""
    return {'status': 'healthy'}, 200
