
from flask import (
    Blueprint,
    request,
    jsonify,
    flash,
    redirect,
    url_for
)

from flask_login import login_required, current_user

from ..extensions import db
from ..models import (
    User,
    Asset,
    SecurityEvent,
    AuditLog
)

from ..analytics import SecureVaultAnalytics
from ..audit_logger import AuditLogger


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# ADMIN ACCESS PROTECTION
def admin_required():

    if not current_user.is_authenticated:
        return jsonify({
            "success": False,
            "message": "Authentication required."
        }), 401

    if current_user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Administrator access required."
        }), 403

    return None


# VIEW ALL USERS
@admin_bp.route("/users")
@login_required
def manage_users():

    access_error = admin_required()

    if access_error:
        return access_error

    users = User.query.order_by(
        User.id.desc()
    ).all()

    return jsonify({
        "success": True,
        "users": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "is_active": user.is_active
            }
            for user in users
        ]
    })


# ACTIVATE OR DEACTIVATE USER
@admin_bp.route(
    "/users/<int:user_id>/status",
    methods=["POST"]
)
@login_required
def update_user_status(user_id):

    access_error = admin_required()

    if access_error:
        return access_error

    user = db.session.get(User, user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    if user.id == current_user.id:
        return jsonify({
            "success": False,
            "message": "You cannot deactivate your own account."
        }), 400

    data = request.get_json(silent=True) or {}

    is_active = data.get("is_active")

    if not isinstance(is_active, bool):
        return jsonify({
            "success": False,
            "message": "A valid account status is required."
        }), 400

    user.is_active = is_active

    try:
        db.session.commit()

        AuditLogger.log_activity(
            action="ADMIN_USER_STATUS_UPDATED",
            description=(
                f"Administrator changed account status "
                f"for user ID {user_id}."
            ),
            resource_type="user",
            resource_id=user_id
        )

        return jsonify({
            "success": True,
            "message": "User account status updated.",
            "user_id": user_id,
            "is_active": user.is_active
        })

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to update user status."
        }), 500


# CHANGE USER ROLE
@admin_bp.route(
    "/users/<int:user_id>/role",
    methods=["POST"]
)
@login_required
def update_user_role(user_id):

    access_error = admin_required()

    if access_error:
        return access_error

    user = db.session.get(User, user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    if user.id == current_user.id:
        return jsonify({
            "success": False,
            "message": "You cannot change your own role."
        }), 400

    data = request.get_json(silent=True) or {}

    new_role = data.get("role")

    if new_role not in {"admin", "user"}:
        return jsonify({
            "success": False,
            "message": "Invalid role."
        }), 400

    user.role = new_role

    try:
        db.session.commit()

        AuditLogger.log_activity(
            action="ADMIN_USER_ROLE_UPDATED",
            description="Administrator changed a user role.",
            resource_type="user",
            resource_id=user_id
        )

        return jsonify({
            "success": True,
            "message": "User role updated successfully.",
            "user_id": user_id,
            "role": user.role
        })

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to update user role."
        }), 500


# VIEW ALL DIGITAL ASSETS
@admin_bp.route("/assets")
@login_required
def manage_assets():

    access_error = admin_required()

    if access_error:
        return access_error

    assets = Asset.query.order_by(
        Asset.created_at.desc()
    ).all()

    return jsonify({
        "success": True,
        "assets": [
            {
                "id": asset.id,
                "filename": asset.original_filename,
                "owner_id": asset.owner_id,
                "file_size": asset.file_size,
                "status": asset.status
            }
            for asset in assets
        ]
    })


# VIEW SECURITY EVENTS
@admin_bp.route("/security-events")
@login_required
def security_events():

    access_error = admin_required()

    if access_error:
        return access_error

    events = SecurityEvent.query.order_by(
        SecurityEvent.created_at.desc()
    ).limit(200).all()

    return jsonify({
        "success": True,
        "events": [
            {
                "id": event.id,
                "event_type": event.event_type,
                "severity": event.severity,
                "status": event.status,
                "description": event.description,
                "created_at": event.created_at.isoformat()
            }
            for event in events
        ]
    })


# VIEW AUDIT LOGS
@admin_bp.route("/audit-logs")
@login_required
def audit_logs():

    access_error = admin_required()

    if access_error:
        return access_error

    logs = AuditLog.query.order_by(
        AuditLog.created_at.desc()
    ).limit(200).all()

    return jsonify({
        "success": True,
        "logs": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "action": log.action,
                "description": log.description,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "created_at": log.created_at.isoformat()
            }
            for log in logs
        ]
    })


# ADMIN ANALYTICS
@admin_bp.route("/analytics")
@login_required
def analytics():

    access_error = admin_required()

    if access_error:
        return access_error

    statistics = (
        SecureVaultAnalytics.generate_dashboard_analytics()
    )

    return jsonify({
        "success": True,
        "analytics": statistics
    })
