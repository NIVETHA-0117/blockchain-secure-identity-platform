
from flask import request
from flask_login import current_user

from .extensions import db
from .models import AuditLog, SecurityEvent


class AuditLoggerError(Exception):
    pass


class AuditLogger:

    MODULE_NAME = "SECUREVAULT-AUDIT"
    VERSION = "1.0"

    # Get current user ID
    @staticmethod
    def get_user_id():

        if current_user.is_authenticated:
            return current_user.id

        return None

    # Get client IP address
    @staticmethod
    def get_ip_address():

        if request:
            return request.remote_addr

        return None

    # Record user activity
    @staticmethod
    def log_activity(
        action,
        description=None,
        resource_type=None,
        resource_id=None,
        user_id=None
    ):

        if not isinstance(action, str) or not action.strip():
            raise AuditLoggerError(
                "Activity action is required."
            )

        log = AuditLog(
            user_id=(
                user_id
                if user_id is not None
                else AuditLogger.get_user_id()
            ),
            action=action.strip(),
            description=description,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=AuditLogger.get_ip_address()
        )

        try:
            db.session.add(log)
            db.session.commit()
            return log

        except Exception as error:
            db.session.rollback()

            raise AuditLoggerError(
                "Activity could not be recorded."
            ) from error

    # Record security event
    @staticmethod
    def log_security_event(
        event_type,
        description,
        severity="low",
        user_id=None
    ):

        valid_severities = {
            "low",
            "medium",
            "high",
            "critical"
        }

        if severity not in valid_severities:
            raise AuditLoggerError(
                "Invalid security event severity."
            )

        if not isinstance(event_type, str) or not event_type.strip():
            raise AuditLoggerError(
                "Security event type is required."
            )

        event = SecurityEvent(
            user_id=(
                user_id
                if user_id is not None
                else AuditLogger.get_user_id()
            ),
            event_type=event_type,
            description=description,
            severity=severity,
            status="open"
        )

        try:
            db.session.add(event)
            db.session.commit()
            return event

        except Exception as error:
            db.session.rollback()

            raise AuditLoggerError(
                "Security event could not be recorded."
            ) from error

    # Retrieve audit records
    @staticmethod
    def get_audit_logs(limit=100):

        if not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise AuditLoggerError(
                "Limit must be between 1 and 1000."
            )

        return AuditLog.query.order_by(
            AuditLog.created_at.desc()
        ).limit(limit).all()

    # Retrieve security events
    @staticmethod
    def get_security_events(limit=100):

        if not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise AuditLoggerError(
                "Limit must be between 1 and 1000."
            )

        return SecurityEvent.query.order_by(
            SecurityEvent.created_at.desc()
        ).limit(limit).all()

    # Module information
    @staticmethod
    def get_module_information():

        return {
            "name": AuditLogger.MODULE_NAME,
            "version": AuditLogger.VERSION,
            "features": [
                "User activity recording",
                "Security event recording",
                "Audit history",
                "Activity filtering"
            ],
            "status": "Active"
        }
