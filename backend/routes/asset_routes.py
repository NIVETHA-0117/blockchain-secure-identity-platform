
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file
)

from flask_login import current_user, login_required

from ..asset_manager import (
    upload_asset,
    get_user_assets,
    get_asset,
    get_asset_path,
    delete_asset,
    AssetManagerError
)

from ..authorization import has_asset_permission
from ..audit_logger import AuditLogger


asset_bp = Blueprint(
    "assets",
    __name__,
    url_prefix="/assets"
)


# DISPLAY USER ASSETS
@asset_bp.route("/")
@login_required
def assets():

    user_assets = get_user_assets(current_user.id)

    return render_template(
        "assets.html",
        assets=user_assets
    )


# UPLOAD DIGITAL ASSET
@asset_bp.route("/upload", methods=["POST"])
@login_required
def upload():

    uploaded_file = request.files.get("file")

    try:
        asset = upload_asset(
            uploaded_file,
            current_user.id
        )

        AuditLogger.log_activity(
            action="ASSET_UPLOAD",
            description="Digital asset uploaded.",
            resource_type="asset",
            resource_id=asset.id
        )

        flash(
            "Asset uploaded successfully.",
            "success"
        )

    except AssetManagerError as error:
        flash(str(error), "danger")

    except Exception:
        flash(
            "An unexpected upload error occurred.",
            "danger"
        )

    return redirect(url_for("assets.assets"))


# DOWNLOAD DIGITAL ASSET
@asset_bp.route("/download/<int:asset_id>")
@login_required
def download(asset_id):

    asset = get_asset(asset_id)

    if not asset:
        flash("Asset not found.", "danger")
        return redirect(url_for("assets.assets"))

    if not has_asset_permission(
        asset_id,
        "download"
    ):
        flash(
            "You do not have permission to download this asset.",
            "danger"
        )
        return redirect(url_for("assets.assets"))

    try:
        file_path = get_asset_path(asset)

        AuditLogger.log_activity(
            action="ASSET_DOWNLOAD",
            description="Digital asset downloaded.",
            resource_type="asset",
            resource_id=asset.id
        )

        return send_file(
            file_path,
            as_attachment=True,
            download_name=asset.original_filename
        )

    except AssetManagerError as error:
        flash(str(error), "danger")

    except Exception:
        flash(
            "Unable to download the asset.",
            "danger"
        )

    return redirect(url_for("assets.assets"))


# DELETE DIGITAL ASSET
@asset_bp.route("/delete/<int:asset_id>", methods=["POST"])
@login_required
def delete(asset_id):

    try:
        asset = get_asset(asset_id)

        if not asset:
            raise AssetManagerError("Asset not found.")

        if (
            asset.owner_id != current_user.id
            and current_user.role != "admin"
        ):
            flash(
                "You cannot delete this asset.",
                "danger"
            )
            return redirect(url_for("assets.assets"))

        delete_asset(
            asset_id,
            asset.owner_id
        )

        AuditLogger.log_activity(
            action="ASSET_DELETE",
            description="Digital asset deleted.",
            resource_type="asset",
            resource_id=asset_id
        )

        flash(
            "Asset deleted successfully.",
            "success"
        )

    except AssetManagerError as error:
        flash(str(error), "danger")

    except Exception:
        flash(
            "Unable to delete the asset.",
            "danger"
        )

    return redirect(url_for("assets.assets"))
