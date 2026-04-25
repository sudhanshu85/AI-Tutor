"""
Session Time Model
Tracks learning session duration for each profile.
"""

from datetime import datetime, timedelta
from app import db


class SessionTime(db.Model):
    """Model for tracking learning session times."""

    __tablename__ = 'session_times'

    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'), nullable=False)
    session_start = db.Column(db.DateTime, nullable=False, default=datetime.utcnow())
    session_end = db.Column(db.DateTime, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)  # Duration in seconds
    created_at = db.Column(db.DateTime, default=datetime.utcnow())

    # Relationships
    profile = db.relationship('Profile', backref=db.backref('session_times', cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<SessionTime {self.id}: {self.duration_seconds}s>'

    def to_dict(self):
        """Convert session to dictionary."""
        return {
            'id': self.id,
            'profile_id': self.profile_id,
            'session_start': self.session_start.isoformat() if self.session_start else None,
            'session_end': self.session_end.isoformat() if self.session_end else None,
            'duration_seconds': self.duration_seconds,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def end_session(self):
        """End the current session and calculate duration."""
        self.session_end = datetime.utcnow()
        if self.session_start:
            delta = self.session_end - self.session_start
            self.duration_seconds = int(delta.total_seconds())
        db.session.commit()
        return self.duration_seconds

    @staticmethod
    def start_session(profile_id):
        """Start a new learning session."""
        session = SessionTime(profile_id=profile_id)
        db.session.add(session)
        db.session.commit()
        return session

    @staticmethod
    def get_by_id(session_id):
        """Get a session by ID."""
        return SessionTime.query.get(session_id)

    @staticmethod
    def get_active_session(profile_id):
        """Get the active (unfinished) session for a profile."""
        return SessionTime.query.filter_by(
            profile_id=profile_id,
            session_end=None
        ).first()

    @staticmethod
    def get_sessions_for_profile(profile_id, limit=100):
        """Get all sessions for a profile."""
        return SessionTime.query.filter_by(
            profile_id=profile_id
        ).order_by(SessionTime.session_start.desc()).limit(limit).all()

    @staticmethod
    def get_time_stats(profile_id):
        """
        Get time statistics for a profile.
        
        Returns:
            dict with today, this_week, this_month total seconds
        """
        now = datetime.utcnow()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())
        month_start = today_start.replace(day=1)

        # Query totals
        today_total = db.session.query(
            db.func.sum(SessionTime.duration_seconds)
        ).filter(
            SessionTime.profile_id == profile_id,
            SessionTime.session_end >= today_start,
            SessionTime.duration_seconds.isnot(None)
        ).scalar() or 0

        week_total = db.session.query(
            db.func.sum(SessionTime.duration_seconds)
        ).filter(
            SessionTime.profile_id == profile_id,
            SessionTime.session_end >= week_start,
            SessionTime.duration_seconds.isnot(None)
        ).scalar() or 0

        month_total = db.session.query(
            db.func.sum(SessionTime.duration_seconds)
        ).filter(
            SessionTime.profile_id == profile_id,
            SessionTime.session_end >= month_start,
            SessionTime.duration_seconds.isnot(None)
        ).scalar() or 0

        # Get total sessions count
        total_sessions = SessionTime.query.filter(
            SessionTime.profile_id == profile_id,
            SessionTime.duration_seconds.isnot(None)
        ).count()

        return {
            'today': int(today_total),
            'this_week': int(week_total),
            'this_month': int(month_total),
            'total_sessions': total_sessions
        }

    @staticmethod
    def get_daily_stats(profile_id, days=30):
        """
        Get daily time stats for the last N days.
        
        Returns:
            list of dicts with date and seconds
        """
        from sqlalchemy import func, Date
        
        now = datetime.utcnow()
        start_date = now - timedelta(days=days)

        # Query daily totals
        results = db.session.query(
            func.date(SessionTime.session_end).label('date'),
            func.sum(SessionTime.duration_seconds).label('seconds')
        ).filter(
            SessionTime.profile_id == profile_id,
            SessionTime.session_end >= start_date,
            SessionTime.duration_seconds.isnot(None)
        ).group_by(
            func.date(SessionTime.session_end)
        ).order_by(
            func.date(SessionTime.session_end)
        ).all()

        return [
            {'date': str(r.date), 'seconds': int(r.seconds or 0)}
            for r in results
        ]
