
import secrets
from datetime import datetime, timezone


class NovaCryptError(Exception):
    """Custom exception for NOVA-CRYPT operations."""
    pass


class NovaCrypt:

    VERSION = "1.0"
    MODULE_NAME = "NOVA-CRYPT"

    # Validate input
    @staticmethod
    def validate_input(data):

        if not isinstance(data, bytes):
            raise NovaCryptError(
                "Input must be provided as bytes."
            )

        if not data:
            raise NovaCryptError(
                "Input data cannot be empty."
            )

        return data

    # Generate operation metadata
    @staticmethod
    def create_metadata():

        return {
            "module": NovaCrypt.MODULE_NAME,
            "version": NovaCrypt.VERSION,
            "operation_time": datetime.now(
                timezone.utc
            ).isoformat(),
            "operation_type": "reversible_transformation",
            "mode": "experimental"
        }

    # Transform data
    @staticmethod
    def transform(data):

        data = NovaCrypt.validate_input(data)

        # Experimental reversible byte transformation
        transformed = bytes(
            (value + 17) % 256
            for value in data
        )

        return {
            "success": True,
            "original_size": len(data),
            "transformed_data": transformed,
            "metadata": NovaCrypt.create_metadata()
        }

    # Reverse transformation
    @staticmethod
    def reverse_transform(transformed_data):

        transformed_data = NovaCrypt.validate_input(
            transformed_data
        )

        restored = bytes(
            (value - 17) % 256
            for value in transformed_data
        )

        return {
            "success": True,
            "restored_data": restored,
            "message": "Data transformation reversed successfully."
        }

    # Generate operation identifier
    @staticmethod
    def generate_operation_id():

        return secrets.token_hex(16)

    # Module information
    @staticmethod
    def get_module_information():

        return {
            "name": NovaCrypt.MODULE_NAME,
            "version": NovaCrypt.VERSION,
            "status": "Experimental",
            "algorithm_type": "Custom reversible byte transformation",
            "reversible": True,
            "uses_aes": False,
            "uses_sha": False,
            "production_security": False
        }
