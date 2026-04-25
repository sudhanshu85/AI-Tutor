"""
Profile Model
Stores user profile information including name and grade level.
"""

from datetime import datetime
from app import db


class Profile(db.Model):
    """Model for storing user profiles."""

    __tablename__ = 'profiles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    grade_level = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow())
    last_active = db.Column(db.DateTime, default=datetime.utcnow(), onupdate=datetime.utcnow())

    # Relationships
    conversations = db.relationship('Conversation', backref='profile', lazy='dynamic',
                                    cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Profile {self.name} (Grade {self.grade_level})>'

    def to_dict(self):
        """Convert profile to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'grade_level': self.grade_level,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_active': self.last_active.isoformat() if self.last_active else None
        }

    @staticmethod
    def get_by_id(profile_id):
        """Get a profile by ID."""
        return Profile.query.get(profile_id)

    @staticmethod
    def get_all():
        """Get all profiles."""
        return Profile.query.order_by(Profile.last_active.desc()).all()

    @staticmethod
    def create(name, grade_level=1):
        """Create a new profile."""
        profile = Profile(name=name, grade_level=grade_level)
        db.session.add(profile)
        db.session.commit()
        return profile

    def update(self, name=None, grade_level=None):
        """Update profile information."""
        if name is not None:
            self.name = name
        if grade_level is not None:
            self.grade_level = grade_level
        db.session.commit()
        return self

    def delete(self):
        """Delete the profile."""
        db.session.delete(self)
        db.session.commit()

    def update_last_active(self):
            """Update the last active timestamp."""
            self.last_active = datetime.utcnow()
            db.session.commit()
