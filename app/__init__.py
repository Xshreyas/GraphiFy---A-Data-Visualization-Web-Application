from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import DevelopmentConfig

def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__, template_folder='./templates')
    app.config.from_object(config_class)
    
    # Initialize SQLAlchemy
    from app.model import db
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    
    # Import and register user loader
    from app.model import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    from app.routes import main
    app.register_blueprint(main)
    
    return app