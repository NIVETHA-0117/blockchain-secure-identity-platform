
from datetime import datetime, timedelta, timezone

from .extensions import db
from .models import Asset, SharedLink
from .security import generate_secure_identifier


class SharingError(Exception):
    pass


def create_shared_link(
    asset_id,
    created_by,
    permission_type="view",
    expiry_hours=24,
    download_limit=None
):
    if permission_type not in {"view", "download"}:
        raise SharingError("Invalid sharing permission.")

    if not isinstance(expiry_hours, int) or not 1 <= expiry_hours <= 720:
        raise SharingError("Expiry must be between 1 and 720 hours.")

    if download_limit is not None:
        if not isinstance(download_limit, int) or download_limit < 1:
            raise SharingError("Invalid download limit.")

    asset = Asset.query.filter_by(
        id=asset_id,
        owner_id=created_by,
        status="active"
    ).first()

    if not asset:
        raise SharingError(
            "You cannot share this asset."
        )

    token = generate_secure_identifier(48)

    shared_link = SharedLink(
        asset_id=asset_id,
        created_by=created_by,
        token_value=token,
        permission_type=permission_type,
        expires_at=datetime.now(timezone.utc) + timedelta(
            hours=expiry_hours
        ),
        download_limit=download_limit,
        download_count=0,
        is_revoked=False
    )

    try:
        db.session.add(shared_link)
        db.session.commit()
        return shared_link

    except Exception as error:
        db.session.rollback()
        raise SharingError(
            "Shared link could not be created."
        ) from error


def verify_shared_link(token):

    if not isinstance(token, str) or not token:
        raise SharingError("Invalid sharing link.")

    shared_link = SharedLink.query.filter_by(
        token_value=token,
        is_revoked=False
    ).first()

    if not shared_link:
        raise SharingError("Sharing link is unavailable.")

    now = datetime.now(timezone.utc)
    expiry = shared_link.expires_at

    if expiry:
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)

        if now >= expiry:
            raise SharingError("Sharing link has expired.")

    if (
        shared_link.download_limit is not None
        and shared_link.download_count >= shared_link.download_limit
    ):
        raise SharingError("Download limit reached.")

    asset = Asset.query.filter_by(
        id=shared_link.asset_id,
        status="active"
    ).first()

    if not asset:
        raise SharingError("Shared asset is unavailable.")

    return shared_link


def record_shared_download(shared_link):

    try:
        db.session.refresh(shared_link)

        if shared_link.is_revoked:
            raise SharingError("Sharing link has been revoked.")

        if (
            shared_link.download_limit is not None
            and shared_link.download_count >= shared_link.download_limit
        ):
            raise SharingError("Download limit reached.")

        shared_link.download_count += 1
        db.session.commit()

        return shared_link.download_count

    except SharingError:
        db.session.rollback()
        raise

    except Exception as error:
        db.session.rollback()
        raise SharingError(
            "Download activity could not be recorded."
        ) from error


def revoke_shared_link(link_id, owner_id):

    shared_link = SharedLink.query.filter_by(
        id=link_id,
        created_by=owner_id
    ).first()

    if not shared_link:
        raise SharingError("Sharing link not found.")

    if shared_link.is_revoked:
        raise SharingError("Sharing link is already revoked.")

    shared_link.is_revoked = True

    try:
        db.session.commit()
        return True

    except Exception as error:
        db.session.rollback()
        raise SharingError(
            "Sharing link could not be revoked."
        ) from error


def get_user_shared_links(user_id):

    return SharedLink.query.filter_by(
        created_by=user_id
    ).order_by(
        SharedLink.created_at.desc()
    ).all()
