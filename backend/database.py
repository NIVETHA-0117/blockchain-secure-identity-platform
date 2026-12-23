
from pathlib import Path

from .extensions import db


def initialize_database(app):
    """
    Prepare the database and create missing tables.
    Existing database records are preserved.
    """

    # Create the instance directory if it does not exist
    instance_path = Path(app.instance_path)
    instance_path.mkdir(parents=True, exist_ok=True)

    # Create the upload directory
    upload_path = Path(app.config["UPLOAD_FOLDER"])
    upload_path.mkdir(parents=True, exist_ok=True)

    # Import models so SQLAlchemy can identify all tables
    from . import models

    # Create missing database tables
    with app.app_context():
        db.create_all()

    print("SecureVault database initialized successfully.")
