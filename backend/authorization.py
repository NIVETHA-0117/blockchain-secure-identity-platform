
from functools import wraps

from flask import abort
from flask_login import current_user, login_required

from .models import Asset, Permission


class AuthorizationError(Exception):
    pass


# ROLE VALIDATION

def is_admin(user=None):
    user = user or current_user

    return (
        user.is_authenticated
        and user.role == "admin"
        and user.is_active
    )


def is_regular_user(user=None):
    user = user or current_user

    return (
        user.is_authenticated
        and user.role == "user"
        and user.is_active
    )


# ADMIN ACCESS DECORATOR

def admin_required(function):

    @wraps(function)
    @login_required
    def decorated_function(*args, **kwargs):

        if not is_admin():
            abort(403)

        return function(*args, **kwargs)

    return decorated_function


# ACTIVE USER ACCESS DECORATOR

def active_user_required(function):

    @wraps(function)
    @login_required
    def decorated_function(*args, **kwargs):

        if not current_user.is_active:
            abort(403)

        return function(*args, **kwargs)

    return decorated_function


# ASSET OWNERSHIP VALIDATION

def is_asset_owner(asset_id, user=None):

    user = user or current_user

    if not user.is_authenticated:
        return False

    asset = Asset.query.filter_by(
        id=asset_id,
        owner_id=user.id,
        status="active"
    ).first()

    return asset is not None


# ASSET PERMISSION VALIDATION

def has_asset_permission(asset_id, permission_type, user=None):

    user = user or current_user

    if not user.is_authenticated or not user.is_active:
        return False

    asset = Asset.query.filter_by(
        id=asset_id,
        status="active"
    ).first()

    if not asset:
        return False

    # Administrators can manage assets through administrative access
    if user.role == "admin":
        return True

    # Asset owners have full access to their own assets
    if asset.owner_id == user.id:
        return True

    # Check explicitly granted permissions
    permission = Permission.query.filter_by(
        asset_id=asset_id,
        user_id=user.id,
        permission_type=permission_type
    ).first()

    return permission is not None


# ASSET ACCESS REQUIREMENT

def require_asset_permission(asset_id, permission_type):

    if not has_asset_permission(asset_id, permission_type):
        raise AuthorizationError(
            "You do not have permission to perform this operation."
        )

    return True


# PERMISSION GRANTING

def grant_asset_permission(
    asset_id,
    target_user_id,
    permission_type,
    granted_by=None
):

    granted_by = granted_by or current_user

    if not granted_by.is_authenticated:
        raise AuthorizationError("Authentication required.")

    if permission_type not in {"view", "download", "edit"}:
        raise AuthorizationError("Invalid permission type.")

    asset = Asset.query.filter_by(
        id=asset_id,
        status="active"
    ).first()

    if not asset:
        raise AuthorizationError("Asset not found.")

    if asset.owner_id != granted_by.id and not is_admin(granted_by):
        raise AuthorizationError(
            "Only the asset owner or an administrator can grant access."
        )

    if asset.owner_id == target_user_id:
        raise AuthorizationError(
            "The asset owner already has full access."
        )

    existing = Permission.query.filter_by(
        asset_id=asset_id,
        user_id=target_user_id,
        permission_type=permission_type
    ).first()

    if existing:
        return existing

    permission = Permission(
        asset_id=asset_id,
        user_id=target_user_id,
        permission_type=permission_type,
        granted_by=granted_by.id
    )

    from .extensions import db

    try:
        db.session.add(permission)
        db.session.commit()
        return permission

    except Exception:
        db.session.rollback()
        raise AuthorizationError(
            "Permission could not be granted."
        )
