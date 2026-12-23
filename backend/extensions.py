
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

# Database management
db = SQLAlchemy()

# User authentication and session management
login_manager = LoginManager()

# Cross-Site Request Forgery protection
csrf = CSRFProtect()
