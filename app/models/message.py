"""
Message Model
Stores individual messages within conversations.
"""

from datetime import datetime
from app import db


class Message(db.Model):
    """Model for storing chat messages."""
    
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow())
    
    def __repr__(self):
        return f'<Message {self.id} ({self.role})>'
    
    def to_dict(self):
        """Convert message to dictionary."""
        return {
            'id': self.id,
            'conversation_id': self.conversation_id,
            'role': self.role,
            'content': self.content,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @staticmethod
    def get_by_id(message_id):
        """Get a message by ID."""
        return Message.query.get(message_id)
    
    @staticmethod
    def create(conversation_id, role, content):
        """Create a new message."""
        message = Message(conversation_id=conversation_id, role=role, content=content)
        db.session.add(message)
        db.session.commit()
        return message
    
    @staticmethod
    def create_batch(conversation_id, messages):
        """
        Create multiple messages in a batch.
        messages: list of dicts with 'role' and 'content' keys
        """
        for msg_data in messages:
            message = Message(
                conversation_id=conversation_id,
                role=msg_data['role'],
                content=msg_data['content']
            )
            db.session.add(message)
        db.session.commit()
        return messages
    
    def delete(self):
        """Delete the message."""
        db.session.delete(self)
        db.session.commit()
