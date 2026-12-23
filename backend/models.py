
from datetime import datetime, timezone

from flask_login import UserMixin
from sqlalchemy import Index

from .extensions import db, login_manager


def current_time():
    return datetime.now(timezone.utc)


# 1. USER TABLE
class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        default="user",
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )

    assets = db.relationship(
        "Asset",
        back_populates="owner",
        lazy=True
    )


# 2. DIGITAL ASSET TABLE
class Asset(db.Model):

    __tablename__ = "assets"

    id = db.Column(db.Integer, primary_key=True)

    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    stored_filename = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    file_type = db.Column(db.String(30))

    file_size = db.Column(db.Integer)

    integrity_value = db.Column(db.String(255))

    status = db.Column(
        db.String(30),
        default="active"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time,
        onupdate=current_time
    )

    owner = db.relationship(
        "User",
        back_populates="assets"
    )


# 3. PERMISSION TABLE
class Permission(db.Model):

    __tablename__ = "permissions"

    id = db.Column(db.Integer, primary_key=True)

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    permission_type = db.Column(
        db.String(30),
        nullable=False
    )

    granted_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )


# 4. SHARED LINK TABLE
class SharedLink(db.Model):

    __tablename__ = "shared_links"

    id = db.Column(db.Integer, primary_key=True)

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    token_value = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    permission_type = db.Column(
        db.String(30),
        default="view"
    )

    expires_at = db.Column(
        db.DateTime(timezone=True)
    )

    download_limit = db.Column(db.Integer)

    download_count = db.Column(
        db.Integer,
        default=0
    )

    is_revoked = db.Column(
        db.Boolean,
        default=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )


# 5. AUDIT LOG TABLE
class AuditLog(db.Model):

    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    action = db.Column(
        db.String(100),
        nullable=False
    )

    resource_type = db.Column(db.String(50))

    resource_id = db.Column(db.Integer)

    description = db.Column(db.Text)

    ip_address = db.Column(db.String(50))

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )


# 6. SECURITY EVENT TABLE
class SecurityEvent(db.Model):

    __tablename__ = "security_events"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    event_type = db.Column(
        db.String(100),
        nullable=False
    )

    severity = db.Column(
        db.String(30),
        default="low"
    )

    description = db.Column(db.Text)

    status = db.Column(
        db.String(30),
        default="open"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )


# 7. BLOCKCHAIN TRANSACTION TABLE
class BlockchainTransaction(db.Model):

    __tablename__ = "blockchain_transactions"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id")
    )

    transaction_reference = db.Column(
        db.String(255),
        unique=True
    )

    transaction_type = db.Column(
        db.String(100),
        nullable=False
    )

    network = db.Column(
        db.String(100),
        default="local-simulation"
    )

    transaction_status = db.Column(
        db.String(30),
        default="pending"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )


# 8. ACCESS REQUEST TABLE
class AccessRequest(db.Model):

    __tablename__ = "access_requests"

    id = db.Column(db.Integer, primary_key=True)

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False
    )

    requester_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    permission_requested = db.Column(
        db.String(30),
        nullable=False
    )

    reason = db.Column(db.Text)

    request_status = db.Column(
        db.String(30),
        default="pending"
    )

    reviewed_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )

    reviewed_at = db.Column(
        db.DateTime(timezone=True)
    )


# 9. KEY GOVERNANCE TABLE
class KeyGovernanceRecord(db.Model):

    __tablename__ = "key_governance_records"

    id = db.Column(db.Integer, primary_key=True)

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id")
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    operation = db.Column(
        db.String(100),
        nullable=False
    )

    governance_status = db.Column(
        db.String(30),
        default="active"
    )

    description = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time
    )


# DATABASE INDEXES
Index("idx_asset_owner", Asset.owner_id)
Index("idx_audit_user", AuditLog.user_id)
Index("idx_security_severity", SecurityEvent.severity)
Index("idx_access_request_status", AccessRequest.request_status)


# FLASK LOGIN USER LOADER
@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None
