"""
Profile Routes
Handles profile creation, editing, and management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from app.models import Profile

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/new', methods=['GET', 'POST'])
def new_profile():
    """Create a new profile."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        grade_level = request.form.get('grade_level', type=int)
        
        if not name:
            return render_template('profile.html', 
                                  error='Please enter a name',
                                  grade_levels=Profile.GRADE_LEVELS if hasattr(Profile, 'GRADE_LEVELS') else range(1, 13))
        
        if not grade_level or grade_level < 1 or grade_level > 12:
            grade_level = 1
        
        # Create the profile
        profile = Profile.create(name=name, grade_level=grade_level)
        
        # Set as current profile in session
        session['profile_id'] = profile.id
        session['profile_name'] = profile.name
        session['grade_level'] = profile.grade_level
        
        return redirect(url_for('chat.chat'))
    
    return render_template('profile.html', 
                          profile=None,
                          grade_levels=range(1, 13))


@profile_bp.route('/<int:profile_id>', methods=['GET', 'POST'])
def edit_profile(profile_id):
    """Edit an existing profile."""
    profile = Profile.get_by_id(profile_id)
    
    if not profile:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        grade_level = request.form.get('grade_level', type=int)
        
        if not name:
            return render_template('profile.html', 
                                  profile=profile,
                                  error='Please enter a name',
                                  grade_levels=range(1, 13))
        
        if not grade_level or grade_level < 1 or grade_level > 12:
            grade_level = profile.grade_level
        
        # Update the profile
        profile.update(name=name, grade_level=grade_level)
        
        # Update session if this is the current profile
        if session.get('profile_id') == profile.id:
            session['profile_name'] = profile.name
            session['grade_level'] = profile.grade_level
        
        return redirect(url_for('chat.chat'))
    
    return render_template('profile.html', 
                          profile=profile,
                          grade_levels=range(1, 13))


@profile_bp.route('/<int:profile_id>/delete', methods=['POST'])
def delete_profile(profile_id):
    """Delete a profile."""
    from app import db
    from sqlalchemy.exc import IntegrityError

    profile = Profile.get_by_id(profile_id)

    if profile:
        try:
            # Delete dependent records first to avoid FK constraint issues
            from app.models import BlockedContentLog, SessionTime

            # Delete blocked content logs for this profile
            BlockedContentLog.query.filter_by(profile_id=profile_id).delete()
            # Delete session times for this profile
            SessionTime.query.filter_by(profile_id=profile_id).delete()
            # Delete conversations (and their messages via cascade)
            from app.models import Conversation
            Conversation.query.filter_by(profile_id=profile_id).delete()

            db.session.commit()

            # Now delete the profile itself
            db.session.delete(profile)
            db.session.commit()

            # Clear session if this was the current profile
            if session.get('profile_id') == profile_id:
                session.pop('profile_id', None)
                session.pop('profile_name', None)
                session.pop('grade_level', None)

        except IntegrityError as e:
            db.session.rollback()
            # Log the error for debugging
            print(f"Error deleting profile {profile_id}: {e}")
            return redirect(url_for('main.index'))
        except Exception as e:
            db.session.rollback()
            print(f"Unexpected error deleting profile {profile_id}: {e}")
            return redirect(url_for('main.index'))

    return redirect(url_for('main.index'))


@profile_bp.route('/api/list')
def list_profiles():
    """API endpoint to list all profiles."""
    profiles = Profile.get_all()
    return jsonify({
        'profiles': [p.to_dict() for p in profiles]
    })
