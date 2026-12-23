
from flask_login import login_user, logout_user, current_user
from sqlalchemy import or_

from .extensions import db
from .models import User
from .security import (
    create_password_hash,
    verify_password,
    validate_username,
    validate_email
)


class AuthenticationError(Exception):
    pass


def register_user(username, email, password):
    username = username.strip() if isinstance(username, str) else ""
    email = email.strip().lower() if isinstance(email, str) else ""

    if not validate_username(username):
        raise AuthenticationError(
            "Username must contain 3–30 letters, numbers, or underscores."
        )

    if not validate_email(email):
        raise AuthenticationError("Please enter a valid email address.")

    if not isinstance(password, str) or len(password) < 8:
        raise AuthenticationError(
            "Password must contain at least 8 characters."
        )

    existing_user = User.query.filter(
        or_(
            User.username == username,
            User.email == email
        )
    ).first()

    if existing_user:
        raise AuthenticationError(
            "Username or email is already registered."
        )

    user = User(
        username=username,
        email=email,
        password_hash=create_password_hash(password),
        role="user"
    )

    try:
        db.session.add(user)
        db.session.commit()
        return user

    except Exception:
        db.session.rollback()
        raise AuthenticationError(
            "Registration could not be completed."
        )


def authenticate_user(login_identifier, password):
    if not isinstance(login_identifier, str) or not isinstance(password, str):
        raise AuthenticationError("Invalid login details.")

    identifier = login_identifier.strip()

    user = User.query.filter(
        or_(
            User.username == identifier,
            User.email == identifier.lower()
        )
    ).first()

    if not user or not user.is_active:
        raise AuthenticationError("Invalid username or password.")

    if not verify_password(password, user.password_hash):
        raise AuthenticationError("Invalid username or password.")

    login_user(user, remember=False)

    return user


def logout_current_user():
    if current_user.is_authenticated:
        logout_user()
        return True

    return False
