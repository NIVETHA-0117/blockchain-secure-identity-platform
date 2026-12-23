
from datetime import datetime, timezone, timedelta

from sqlalchemy import func

from .extensions import db
from .models import (
    User,
    Asset,
    Permission,
    SharedLink,
    AuditLog,
    SecurityEvent,
    BlockchainTransaction,
    AccessRequest,
    KeyGovernanceRecord
)


class AnalyticsError(Exception):
    pass


class SecureVaultAnalytics:

    MODULE_NAME = "SECUREVAULT-ANALYTICS"
    VERSION = "1.0"

    # Get overall system statistics
    @staticmethod
    def get_system_overview():

        return {
            "total_users": User.query.count(),

            "active_users": User.query.filter_by(
                is_active=True
            ).count(),

            "total_assets": Asset.query.filter_by(
                status="active"
            ).count(),

            "total_permissions": Permission.query.count(),

            "total_shared_links": SharedLink.query.count(),

            "active_shared_links": SharedLink.query.filter_by(
                is_revoked=False
            ).count(),

            "total_audit_logs": AuditLog.query.count(),

            "total_security_events": SecurityEvent.query.count(),

            "pending_access_requests": AccessRequest.query.filter_by(
                request_status="pending"
            ).count(),

            "total_blockchain_records": BlockchainTransaction.query.count(),

            "total_key_governance_records": (
                KeyGovernanceRecord.query.count()
            )
        }

    # Get assets belonging to a particular user
    @staticmethod
    def get_user_asset_statistics(user_id):

        assets = Asset.query.filter_by(
            owner_id=user_id,
            status="active"
        ).all()

        total_size = sum(
            asset.file_size or 0
            for asset in assets
        )

        file_types = {}

        for asset in assets:

            extension = asset.file_type or "unknown"

            file_types[extension] = (
                file_types.get(extension, 0) + 1
            )

        return {
            "total_assets": len(assets),
            "total_storage_bytes": total_size,
            "total_storage_mb": round(
                total_size / (1024 * 1024),
                2
            ),
            "file_types": file_types
        }

    # Get recent asset uploads
    @staticmethod
    def get_recent_upload_statistics(days=7):

        if not isinstance(days, int) or not 1 <= days <= 365:
            raise AnalyticsError(
                "Days must be between 1 and 365."
            )

        cutoff = (
            datetime.now(timezone.utc)
            - timedelta(days=days)
        )

        return Asset.query.filter(
            Asset.created_at >= cutoff,
            Asset.status == "active"
        ).count()

    # Get security event statistics
    @staticmethod
    def get_security_statistics():

        severity_levels = [
            "low",
            "medium",
            "high",
            "critical"
        ]

        statistics = {}

        for severity in severity_levels:

            statistics[severity] = SecurityEvent.query.filter_by(
                severity=severity
            ).count()

        statistics["open"] = SecurityEvent.query.filter_by(
            status="open"
        ).count()

        statistics["resolved"] = SecurityEvent.query.filter_by(
            status="resolved"
        ).count()

        return statistics

    # Get user activity statistics
    @staticmethod
    def get_user_activity_statistics(user_id):

        return {
            "total_actions": AuditLog.query.filter_by(
                user_id=user_id
            ).count(),

            "recent_actions": AuditLog.query.filter(
                AuditLog.user_id == user_id,
                AuditLog.created_at >= (
                    datetime.now(timezone.utc)
                    - timedelta(days=7)
                )
            ).count()
        }

    # Get permission statistics
    @staticmethod
    def get_permission_statistics():

        return {
            "view_permissions": Permission.query.filter_by(
                permission_type="view"
            ).count(),

            "download_permissions": Permission.query.filter_by(
                permission_type="download"
            ).count(),

            "edit_permissions": Permission.query.filter_by(
                permission_type="edit"
            ).count()
        }

    # Get blockchain transaction statistics
    @staticmethod
    def get_blockchain_statistics():

        return {
            "total_records": BlockchainTransaction.query.count(),

            "confirmed": BlockchainTransaction.query.filter_by(
                transaction_status="confirmed"
            ).count(),

            "pending": BlockchainTransaction.query.filter_by(
                transaction_status="pending"
            ).count(),

            "failed": BlockchainTransaction.query.filter_by(
                transaction_status="failed"
            ).count(),

            "simulated": BlockchainTransaction.query.filter_by(
                network="local-simulation"
            ).count()
        }

    # Generate complete dashboard analytics
    @staticmethod
    def generate_dashboard_analytics():

        return {
            "module": SecureVaultAnalytics.MODULE_NAME,
            "version": SecureVaultAnalytics.VERSION,

            "overview": (
                SecureVaultAnalytics.get_system_overview()
            ),

            "security": (
                SecureVaultAnalytics.get_security_statistics()
            ),

            "permissions": (
                SecureVaultAnalytics.get_permission_statistics()
            ),

            "blockchain": (
                SecureVaultAnalytics.get_blockchain_statistics()
            ),

            "generated_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    # Module information
    @staticmethod
    def get_module_information():

        return {
            "name": SecureVaultAnalytics.MODULE_NAME,
            "version": SecureVaultAnalytics.VERSION,
            "status": "Active",
            "features": [
                "System statistics",
                "User activity analytics",
                "Asset storage analytics",
                "Security event analytics",
                "Permission analytics",
                "Blockchain record analytics"
            ],
            "uses_aes": False,
            "uses_sha": False
        }
