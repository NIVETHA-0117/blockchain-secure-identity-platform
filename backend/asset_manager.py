
import os
from pathlib import Path

from flask import current_app
from werkzeug.utils import secure_filename

from .extensions import db
from .models import Asset, current_time
from .security import (
    validate_filename,
    validate_file_extension,
    generate_storage_filename
)


class AssetManagerError(Exception):
    pass


def get_upload_directory():
    directory = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def upload_asset(file, owner_id):

    if not file or not file.filename:
        raise AssetManagerError("Please select a file.")

    original_filename = secure_filename(file.filename)

    if not validate_filename(original_filename):
        raise AssetManagerError("Invalid filename.")

    allowed_extensions = current_app.config["ALLOWED_EXTENSIONS"]

    if not validate_file_extension(
        original_filename,
        allowed_extensions
    ):
        raise AssetManagerError("File type is not allowed.")

    directory = get_upload_directory()

    stored_filename = generate_storage_filename(original_filename)
    destination = directory / stored_filename

    try:
        file.save(destination)

        file_size = destination.stat().st_size

        if file_size <= 0:
            destination.unlink(missing_ok=True)
            raise AssetManagerError("Empty files are not allowed.")

        if file_size > current_app.config["MAX_CONTENT_LENGTH"]:
            destination.unlink(missing_ok=True)
            raise AssetManagerError("File exceeds the upload size limit.")

        asset = Asset(
            owner_id=owner_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_type=Path(original_filename).suffix.lower(),
            file_size=file_size,
            status="active"
        )

        db.session.add(asset)
        db.session.commit()

        return asset

    except AssetManagerError:
        raise

    except Exception as error:
        db.session.rollback()

        if destination.exists():
            destination.unlink(missing_ok=True)

        raise AssetManagerError(
            "The file could not be uploaded."
        ) from error


def get_user_assets(owner_id):

    return Asset.query.filter_by(
        owner_id=owner_id,
        status="active"
    ).order_by(
        Asset.created_at.desc()
    ).all()


def get_asset(asset_id):

    return Asset.query.filter_by(
        id=asset_id,
        status="active"
    ).first()


def get_asset_path(asset):

    if not asset:
        raise AssetManagerError("Asset not found.")

    directory = get_upload_directory()
    file_path = (directory / asset.stored_filename).resolve()

    if file_path.parent != directory:
        raise AssetManagerError("Invalid storage location.")

    if not file_path.is_file():
        raise AssetManagerError("Stored file is unavailable.")

    return file_path


def delete_asset(asset_id, owner_id):

    asset = Asset.query.filter_by(
        id=asset_id,
        owner_id=owner_id,
        status="active"
    ).first()

    if not asset:
        raise AssetManagerError("Asset not found.")

    file_path = get_upload_directory() / asset.stored_filename

    asset.status = "deleted"
    asset.updated_at = current_time()

    try:
        db.session.commit()

    except Exception as error:
        db.session.rollback()
        raise AssetManagerError(
            "Asset deletion could not be completed."
        ) from error

    try:
        if file_path.exists():
            file_path.unlink()

    except OSError:
        # Database records remain marked deleted.
        raise AssetManagerError(
            "Asset record was deleted, but its stored file needs cleanup."
        )

    return True
