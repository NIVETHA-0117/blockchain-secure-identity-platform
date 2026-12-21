
from flask_pymongo import PyMongo
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager

# MongoDB connection manager
mongo = PyMongo()

# CSRF protection for forms
csrf = CSRFProtect()

# User authentication manager
login_manager = LoginManager()

# Login page configuration
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"
