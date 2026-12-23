
import secrets
from datetime import datetime, timezone

from .extensions import db
from .models import KeyGovernanceRecord


class KeyGovernanceError(Exception):
    pass


class KeyGovernance:

    MODULE_NAME = "NOVA-KEY-GOVERNANCE"
    VERSION = "1.0"

    VALID_OPERATIONS = {
        "created",
        "assigned",
        "rotated",
        "revoked",
        "suspended",
        "restored"
    }

    VALID_STATUSES = {
        "active",
        "suspended",
        "revoked"
    }

    @staticmethod
    def generate_record_identifier():
        return secrets.token_hex(16)

    @staticmethod
    def validate_status(status):

        if status not in KeyGovernance.VALID_STATUSES:
            raise KeyGovernanceError(
                "Invalid governance status."
            )

        return True

    @staticmethod
    def create_record(
        user_id,
        asset_id,
        operation="created",
        description=None
    ):

        if operation not in KeyGovernance.VALID_OPERATIONS:
            raise KeyGovernanceError(
                "Invalid governance operation."
            )

        record = KeyGovernanceRecord(
            user_id=user_id,
            asset_id=asset_id,
            operation=operation,
            governance_status="active",
            description=description or "Governance record created."
        )

        try:
            db.session.add(record)
            db.session.commit()

            return record

        except Exception as error:
            db.session.rollback()

            raise KeyGovernanceError(
                "Could not create governance record."
            ) from error

    @staticmethod
    def get_asset_records(asset_id):

        return KeyGovernanceRecord.query.filter_by(
            asset_id=asset_id
        ).order_by(
            KeyGovernanceRecord.created_at.desc()
        ).all()

    @staticmethod
    def update_status(record_id, new_status, user_id):

        KeyGovernance.validate_status(new_status)

        record = db.session.get(
            KeyGovernanceRecord,
            record_id
        )

        if not record:
            raise KeyGovernanceError(
                "Governance record not found."
            )

        if record.governance_status == "revoked":
            raise KeyGovernanceError(
                "A revoked record cannot be changed."
            )

        if new_status == "active":
            operation = "restored"

        elif new_status == "suspended":
            operation = "suspended"

        else:
            operation = "revoked"

        record.governance_status = new_status
        record.operation = operation
        record.user_id = user_id
        record.description = (
            f"Governance status changed to {new_status}."
        )

        try:
            db.session.commit()
            return record

        except Exception as error:
            db.session.rollback()

            raise KeyGovernanceError(
                "Governance status could not be updated."
            ) from error

    @staticmethod
    def get_module_information():

        return {
            "name": KeyGovernance.MODULE_NAME,
            "version": KeyGovernance.VERSION,
            "status": "Experimental",
            "features": [
                "Governance record creation",
                "Status management",
                "Access lifecycle tracking",
                "Revocation history",
                "Asset governance history"
            ],
            "uses_aes": False,
            "uses_sha": False
        }
