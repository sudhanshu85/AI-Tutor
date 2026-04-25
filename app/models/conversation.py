"""
Conversation Model
Stores conversation sessions for each profile.
"""

from datetime import datetime
from app import db
from app.models.message import Message


class Conversation(db.Model):
    """Model for storing conversation sessions."""
    
    __tablename__ = 'conversations'
    
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'), nullable=False)
    title = db.Column(db.String(200), default='New Conversation')
    created_at = db.Column(db.DateTime, default=datetime.utcnow())
    updated_at = db.Column(db.DateTime, default=datetime.utcnow(), onupdate=datetime.utcnow())
    
    # Relationships
    messages = db.relationship('Message', backref='conversation', lazy='dynamic',
                              cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Conversation {self.id}: {self.title}>'
    
    def to_dict(self):
        """Convert conversation to dictionary."""
        return {
            'id': self.id,
            'profile_id': self.profile_id,
            'title': self.title,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'message_count': self.messages.count()
        }
    
    @staticmethod
    def get_by_id(conversation_id):
        """Get a conversation by ID."""
        return Conversation.query.get(conversation_id)
    
    @staticmethod
    def get_by_profile(profile_id):
        """Get all conversations for a profile."""
        return Conversation.query.filter_by(profile_id=profile_id).order_by(
            Conversation.updated_at.desc()).all()
    
    @staticmethod
    def create(profile_id, title='New Conversation'):
        """Create a new conversation."""
        conversation = Conversation(profile_id=profile_id, title=title)
        db.session.add(conversation)
        db.session.commit()
        return conversation
    
    def update_title(self, title):
        """Update conversation title."""
        self.title = title
        db.session.commit()
        return self
    
    def delete(self):
        """Delete the conversation."""
        db.session.delete(self)
        db.session.commit()
    
    def get_messages(self, limit=None):
        """Get messages for this conversation."""
        query = self.messages.order_by(Message.created_at.asc())
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_last_message(self):
        """Get the last message in the conversation."""
        return self.messages.order_by(Message.created_at.desc()).first()
