from flask import Flask,render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_talisman import Talisman
from .hasher import hash_password,fernet
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    #loads environment variables from .env file
    env=os.getenv('FLASK_ENV')
    app = Flask(__name__)
    if env == 'production':
        from config import ProductionConfig
        app.config.from_object(ProductionConfig)
    else:
        from config import DebugConfig
        app.config.from_object(DebugConfig)
    
    db.init_app(app)
  
    login_manager.init_app(app)
    csp={
        'default-src': ["'self'"],
        'style-src': ["https://cdn.jsdelivr.net"],
        'script-src': ["'self'","https://cdn.jsdelivr.net/npm/sweetalert2@11"]

    }
    permissions={
        "geolocation":[],
        "microphone":[],
        "camera":[]
    }
    Talisman(app, content_security_policy=csp, permissions_policy=permissions,frame_options='DENY')

    from .routes import main
    app.register_blueprint(main)

    from .errors import init_app as init_errors
    init_errors(app)

    with app.app_context():
        from .models import User
        db.drop_all()
        db.create_all()

        users = [
            {"username": "user1@email.com", "password": "Userpass!23", "role": "user", "bio": "I'm a basic user"},
            {"username": "mod1@email.com", "password": "Modpass!23", "role": "moderator", "bio": "I'm a moderator"},
            {"username": "admin1@email.com", "password": "Adminpass!23", "role": "admin", "bio": "I'm an administrator"}
        ]

        for user in users:
            #hashes password and encrypts bio before storing in database
            user = User(username=user["username"], password=hash_password(user["password"]), role=user["role"], bio=fernet.encrypt(user["bio"].encode()))
            db.session.add(user)
            db.session.commit()


   
   

    return app
#for flask_login
@login_manager.user_loader
def load_user(user_id):
    from .models import User
    return User.query.get(int(user_id))




