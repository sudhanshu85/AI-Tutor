"""
Routes Package
"""

from app.routes.main import main_bp
from app.routes.chat import chat_bp
from app.routes.profile import profile_bp
from app.routes.parental import parental_bp
from app.routes.stats import stats_bp

__all__ = ['main_bp', 'chat_bp', 'profile_bp', 'parental_bp', 'stats_bp']
