
from datetime import datetime, timezone, timedelta

from .extensions import db
from .models import SecurityEvent
from .aegis_x import AegisX


class MonitoringError(Exception):
    pass


class SecurityMonitoring:

    MODULE_NAME = "SECUREVAULT-MONITOR"
    VERSION = "1.0"

    # Get recent security events
    @staticmethod
    def get_recent_events(limit=100):

        if not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise MonitoringError(
                "Limit must be between 1 and 1000."
            )

        return SecurityEvent.query.order_by(
            SecurityEvent.created_at.desc()
        ).limit(limit).all()

    # Count events by severity
    @staticmethod
    def get_severity_summary():

        severities = [
            "low",
            "medium",
            "high",
            "critical"
        ]

        summary = {}

        for severity in severities:
            summary[severity] = SecurityEvent.query.filter_by(
                severity=severity
            ).count()

        return summary

    # Count open and resolved events
    @staticmethod
    def get_status_summary():

        return {
            "open": SecurityEvent.query.filter_by(
                status="open"
            ).count(),

            "resolved": SecurityEvent.query.filter_by(
                status="resolved"
            ).count()
        }

    # Get events from the previous 24 hours
    @staticmethod
    def get_recent_event_count():

        cutoff_time = (
            datetime.now(timezone.utc)
            - timedelta(hours=24)
        )

        return SecurityEvent.query.filter(
            SecurityEvent.created_at >= cutoff_time
        ).count()

    # Evaluate a security event
    @staticmethod
    def evaluate_event(event_type, event_count=1):

        return AegisX.evaluate_event(
            event_type=event_type,
            event_count=event_count
        )

    # Generate monitoring dashboard summary
    @staticmethod
    def generate_monitoring_summary():

        severity_summary = (
            SecurityMonitoring.get_severity_summary()
        )

        status_summary = (
            SecurityMonitoring.get_status_summary()
        )

        recent_count = (
            SecurityMonitoring.get_recent_event_count()
        )

        total_events = sum(severity_summary.values())

        return {
            "module": SecurityMonitoring.MODULE_NAME,
            "version": SecurityMonitoring.VERSION,
            "total_events": total_events,
            "recent_24_hour_events": recent_count,
            "severity": severity_summary,
            "status": status_summary,
            "monitoring_status": "Active",
            "generated_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    # Resolve a security event
    @staticmethod
    def resolve_event(event_id):

        event = db.session.get(
            SecurityEvent,
            event_id
        )

        if event is None:
            raise MonitoringError(
                "Security event was not found."
            )

        event.status = "resolved"

        try:
            db.session.commit()
            return event

        except Exception as error:
            db.session.rollback()

            raise MonitoringError(
                "Unable to resolve security event."
            ) from error

    # Module information
    @staticmethod
    def get_module_information():

        return {
            "name": SecurityMonitoring.MODULE_NAME,
            "version": SecurityMonitoring.VERSION,
            "features": [
                "Security event monitoring",
                "Severity classification",
                "Event status tracking",
                "24-hour event statistics",
                "AEGIS-X risk assessment"
            ],
            "status": "Active"
        }
