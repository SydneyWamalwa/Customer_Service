import os
from datetime import datetime
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app():
    """Application factory function to create and configure the Flask app"""
    app = Flask(__name__, static_folder='static', template_folder='templates')
    
    # Configure the app
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-for-development-only')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///customer_service.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions with the app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    
    # Set up login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Register blueprints
    from auth.routes import auth_bp
    from main.routes import main_bp
    from agent.routes import agent_bp
    from training.routes import training_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(agent_bp)
    app.register_blueprint(training_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Add custom functions to Jinja2 environment
    @app.context_processor
    def utility_processor():
        return {
            'now': datetime.now
        }
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)