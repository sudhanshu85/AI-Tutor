"""
AI Tutor Application Factory
Creates and configures the Flask application instance.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()


def create_app(config_name='default'):
    """Create and configure the Flask application."""
    app = Flask(__name__,
                instance_relative_config=True,
                template_folder='templates',
                static_folder='static')
    
    # Load configuration
    from app.config import config
    app.config.from_object(config[config_name])
    
    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass
    
    # Initialize extensions
    db.init_app(app)
    
    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.chat import chat_bp
    from app.routes.profile import profile_bp
    from app.routes.parental import parental_bp
    from app.routes.stats import stats_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(chat_bp, url_prefix='/chat')
    app.register_blueprint(profile_bp, url_prefix='/profile')
    app.register_blueprint(parental_bp, url_prefix='/parental')
    app.register_blueprint(stats_bp, url_prefix='/stats')
    
    # Create database tables
    with app.app_context():
        db.create_all()

    return app
