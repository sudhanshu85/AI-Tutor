#!/usr/bin/env python3
"""
AI Tutor Application Entry Point
Run this script to start the Flask development server.
"""

import os
import sys
import argparse

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Profile, Conversation, Message, BlockedContentLog


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(description='AI Tutor Application')
    parser.add_argument('--init-db', action='store_true', help='Initialize the database')
    parser.add_argument('--host', type=str, default=None, help='Host to bind to')
    parser.add_argument('--port', type=int, default=None, help='Port to bind to')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    args = parser.parse_args()
    
    # Create the app
    app = create_app()
    
    # Initialize database if requested
    if args.init_db:
        with app.app_context():
            db.create_all()
            print("Database initialized successfully!")
            return
    
    # Get configuration from app config or command line
    host = args.host or app.config.get('HOST', '0.0.0.0')
    port = args.port or app.config.get('PORT', 5000)
    debug = args.debug or app.config.get('DEBUG', False)
    
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     📚  AI Tutor - Starting Server  📚                       ║
║                                                              ║
║     Local:    http://localhost:{port:<5}                     ║
║     Network:  http://<your-ip>:{port:<5}                     ║
║                                                              ║
║     Press Ctrl+C to stop the server                          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Run the app
    app.run(host=host, port=port, debug=debug, threaded=True)


if __name__ == '__main__':
    main()
