
from datetime import datetime, timezone


class AegisXError(Exception):
    pass


class AegisX:

    MODULE_NAME = "AEGIS-X"
    VERSION = "1.0"

    # Risk weights
    RISK_WEIGHTS = {
        "failed_login": 20,
        "repeated_failed_login": 35,
        "unusual_access": 25,
        "unauthorized_access": 45,
        "suspicious_download": 30,
        "permission_violation": 40,
        "asset_modification": 25,
        "expired_link_access": 15
    }

    # Evaluate a security event
    @staticmethod
    def evaluate_event(event_type, event_count=1):

        if event_type not in AegisX.RISK_WEIGHTS:
            raise AegisXError(
                "Unknown security event type."
            )

        if (
            not isinstance(event_count, int)
            or isinstance(event_count, bool)
            or event_count < 1
        ):
            raise AegisXError(
                "Event count must be a positive integer."
            )

        base_score = AegisX.RISK_WEIGHTS[event_type]

        # Increase risk for repeated events
        score = min(
            100,
            base_score + ((event_count - 1) * 5)
        )

        return AegisX.generate_assessment(
            event_type,
            score,
            event_count
        )

    # Generate risk assessment
    @staticmethod
    def generate_assessment(
        event_type,
        score,
        event_count
    ):

        if score < 30:
            risk_level = "LOW"
            recommendation = "Continue normal monitoring."

        elif score < 60:
            risk_level = "MEDIUM"
            recommendation = "Review the activity."

        elif score < 85:
            risk_level = "HIGH"
            recommendation = "Investigate the activity."

        else:
            risk_level = "CRITICAL"
            recommendation = "Restrict the affected operation and investigate."

        return {
            "module": AegisX.MODULE_NAME,
            "event_type": event_type,
            "risk_score": score,
            "risk_level": risk_level,
            "event_count": event_count,
            "explanation": (
                f"Detected {event_count} occurrence(s) "
                f"of {event_type.replace('_', ' ')}."
            ),
            "recommendation": recommendation,
            "assessed_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    # Analyze multiple events
    @staticmethod
    def evaluate_multiple_events(events):

        if not isinstance(events, list):
            raise AegisXError(
                "Events must be provided as a list."
            )

        results = []

        for event in events:

            if not isinstance(event, dict):
                raise AegisXError(
                    "Each event must be a dictionary."
                )

            results.append(
                AegisX.evaluate_event(
                    event.get("event_type"),
                    event.get("event_count", 1)
                )
            )

        return results

    # Module information
    @staticmethod
    def get_module_information():

        return {
            "name": AegisX.MODULE_NAME,
            "version": AegisX.VERSION,
            "status": "Experimental",
            "method": "Rule-based risk assessment",
            "risk_levels": [
                "LOW",
                "MEDIUM",
                "HIGH",
                "CRITICAL"
            ],
            "uses_aes": False,
            "uses_sha": False
        }
