import os

class Config:
    SECRET_KEY = 'vulnerable_secret_key' # VULNERABLE: Weak secret key
    SQLALCHEMY_DATABASE_URI = 'sqlite:///blackforest.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # VULNERABLE: Session Management Flaws
    # Missing Secure and HttpOnly flags
    SESSION_COOKIE_HTTPONLY = False
    SESSION_COOKIE_SECURE = False
    
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'blackforest/static/uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
