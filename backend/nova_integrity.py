
import secrets
from datetime import datetime, timezone


class NovaIntegrityError(Exception):
    pass


class NovaIntegrity:

    MODULE_NAME = "NOVA-INTEGRITY"
    VERSION = "1.0"

    # Validate file data
    @staticmethod
    def validate_data(data):

        if not isinstance(data, bytes):
            raise NovaIntegrityError(
                "File content must be provided as bytes."
            )

        return data

    # Capture original asset state
    @staticmethod
    def capture_baseline(data):

        data = NovaIntegrity.validate_data(data)

        return {
            "baseline_id": secrets.token_hex(16),
            "content_snapshot": bytes(data),
            "content_size": len(data),
            "captured_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "module": NovaIntegrity.MODULE_NAME,
            "version": NovaIntegrity.VERSION
        }

    # Compare current content with original baseline
    @staticmethod
    def compare_asset(baseline, current_data):

        current_data = NovaIntegrity.validate_data(
            current_data
        )

        if not isinstance(baseline, dict):
            raise NovaIntegrityError(
                "Invalid baseline information."
            )

        original_data = baseline.get("content_snapshot")

        if not isinstance(original_data, bytes):
            raise NovaIntegrityError(
                "Original content snapshot is unavailable."
            )

        if original_data == current_data:
            status = "UNCHANGED"
            message = "Asset content matches the original baseline."

        else:
            status = "MODIFIED"
            message = "Asset content differs from the original baseline."

        return {
            "baseline_id": baseline.get("baseline_id"),
            "status": status,
            "is_modified": original_data != current_data,
            "original_size": len(original_data),
            "current_size": len(current_data),
            "message": message,
            "checked_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    # Check whether the asset has changed
    @staticmethod
    def verify_asset(baseline, current_data):

        result = NovaIntegrity.compare_asset(
            baseline,
            current_data
        )

        return result["status"] == "UNCHANGED"

    # Module information
    @staticmethod
    def get_module_information():

        return {
            "name": NovaIntegrity.MODULE_NAME,
            "version": NovaIntegrity.VERSION,
            "status": "Experimental",
            "method": "Direct content comparison",
            "uses_aes": False,
            "uses_sha": False,
            "detects_content_changes": True
        }
