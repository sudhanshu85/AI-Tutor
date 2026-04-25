"""
Blocked Content Log Model
Stores logs of blocked content attempts for parental review.
"""

from datetime import datetime
from app import db


class BlockedContentLog(db.Model):
    """Model for logging blocked content attempts."""
    
    __tablename__ = 'blocked_content_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'), nullable=False)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=True)
    category = db.Column(db.String(50), nullable=False)  # 'medical', 'dangerous', 'personal', etc.
    original_input = db.Column(db.Text, nullable=False)
    blocked_at = db.Column(db.DateTime, default=datetime.utcnow())
    
    # Relationships
    profile = db.relationship('Profile', backref=db.backref('blocked_logs', cascade='all, delete-orphan'))
    conversation = db.relationship('Conversation', backref=db.backref('blocked_logs', cascade='all, delete-orphan'))
    
    def __repr__(self):
        return f'<BlockedContentLog {self.id}: {self.category}>'
    
    def to_dict(self):
        """Convert log to dictionary."""
        return {
            'id': self.id,
            'profile_id': self.profile_id,
            'profile_name': self.profile.name if self.profile else None,
            'conversation_id': self.conversation_id,
            'category': self.category,
            'original_input': self.original_input,
            'blocked_at': self.blocked_at.isoformat() if self.blocked_at else None
        }
    
    @staticmethod
    def get_by_id(log_id):
        """Get a log by ID."""
        return BlockedContentLog.query.get(log_id)
    
    @staticmethod
    def get_by_profile(profile_id, limit=100):
        """Get blocked content logs for a profile."""
        return BlockedContentLog.query.filter_by(
            profile_id=profile_id
        ).order_by(BlockedContentLog.blocked_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_all(limit=100):
        """Get all blocked content logs."""
        return BlockedContentLog.query.order_by(
            BlockedContentLog.blocked_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def create(profile_id, category, original_input, conversation_id=None):
        """Create a new blocked content log."""
        log = BlockedContentLog(
            profile_id=profile_id,
            conversation_id=conversation_id,
            category=category,
            original_input=original_input
        )
        db.session.add(log)
        db.session.commit()
        return log
    
    def delete(self):
        """Delete the log."""
        db.session.delete(self)
        db.session.commit()
