
import secrets
import re
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename


# PASSWORD MANAGEMENT

def create_password_hash(password):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    return generate_password_hash(password, method="scrypt")


def verify_password(password, stored_hash):
    if not password or not stored_hash:
        return False

    return check_password_hash(stored_hash, password)


# SECURE RANDOM IDENTIFIERS

def generate_secure_identifier(length=32):
    if not isinstance(length, int) or length < 16 or length > 128:
        raise ValueError("Identifier length must be between 16 and 128.")

    return secrets.token_urlsafe(length)


# USER INPUT VALIDATION

def validate_username(username):
    if not isinstance(username, str):
        return False

    return bool(re.fullmatch(r"[A-Za-z0-9_]{3,30}", username))


def validate_email(email):
    if not isinstance(email, str):
        return False

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


# FILE VALIDATION

def validate_filename(filename):
    if not isinstance(filename, str) or not filename.strip():
        return False

    safe_name = secure_filename(filename)

    return bool(safe_name and Path(safe_name).suffix)


def validate_file_extension(filename, allowed_extensions):
    if not validate_filename(filename):
        return False

    extension = Path(filename).suffix.lower().lstrip(".")

    return extension in allowed_extensions


def validate_file_size(file_size, maximum_size):
    if not isinstance(file_size, int):
        return False

    return 0 < file_size <= maximum_size


# SECURE STORAGE NAME

def generate_storage_filename(original_filename):
    if not validate_filename(original_filename):
        raise ValueError("Invalid filename.")

    extension = Path(secure_filename(original_filename)).suffix.lower()

    unique_identifier = secrets.token_hex(16)

    return f"{unique_identifier}{extension}"
