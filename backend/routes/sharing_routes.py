
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
    abort
)

from flask_login import current_user, login_required

from ..sharing import (
    create_shared_link,
    verify_shared_link,
    record_shared_download,
    revoke_shared_link,
    get_user_shared_links,
    SharingError
)

from ..asset_manager import get_asset_path
from ..models import Asset
from ..audit_logger import AuditLogger


sharing_bp = Blueprint(
    "sharing",
    __name__,
    url_prefix="/sharing"
)


# DISPLAY USER SHARING LINKS
@sharing_bp.route("/")
@login_required
def shared_assets():

    links = get_user_shared_links(current_user.id)

    return render_template(
        "shared_assets.html",
        shared_links=links
    )


# CREATE SHARING LINK
@sharing_bp.route("/create/<int:asset_id>", methods=["POST"])
@login_required
def create_link(asset_id):

    permission_type = request.form.get(
        "permission_type",
        "view"
    )

    try:
        expiry_hours = int(
            request.form.get("expiry_hours", 24)
        )

        download_limit_value = request.form.get(
            "download_limit",
            ""
        )

        download_limit = (
            int(download_limit_value)
            if download_limit_value.strip()
            else None
        )

        shared_link = create_shared_link(
            asset_id=asset_id,
            created_by=current_user.id,
            permission_type=permission_type,
            expiry_hours=expiry_hours,
            download_limit=download_limit
        )

        AuditLogger.log_activity(
            action="SHARED_LINK_CREATED",
            description="A digital asset sharing link was created.",
            resource_type="asset",
            resource_id=asset_id
        )

        share_url = url_for(
            "sharing.access_shared_asset",
            token=shared_link.token_value,
            _external=True
        )

        flash(
            f"Sharing link created: {share_url}",
            "success"
        )

    except (ValueError, SharingError) as error:
        flash(str(error), "danger")

    except Exception:
        flash(
            "Unable to create sharing link.",
            "danger"
        )

    return redirect(url_for("assets.assets"))


# ACCESS SHARED ASSET
@sharing_bp.route("/access/<token>", methods=["GET"])
def access_shared_asset(token):

    try:
        shared_link = verify_shared_link(token)

        asset = db_asset = Asset.query.filter_by(
            id=shared_link.asset_id,
            status="active"
        ).first()

        if not asset:
            raise SharingError("Shared asset is unavailable.")

        return render_template(
            "shared_assets.html",
            shared_links=[],
            shared_asset=asset,
            permission_type=shared_link.permission_type,
            download_url=url_for(
                "sharing.download_shared_asset",
                token=token
            )
        )

    except SharingError:
        flash(
            "This sharing link is invalid, expired, or revoked.",
            "danger"
        )

        return redirect(url_for("index"))


# DOWNLOAD SHARED ASSET
@sharing_bp.route("/download/<token>", methods=["GET"])
def download_shared_asset(token):

    try:
        shared_link = verify_shared_link(token)

        if shared_link.permission_type != "download":
            abort(403)

        asset = Asset.query.filter_by(
            id=shared_link.asset_id,
            status="active"
        ).first()

        if not asset:
            raise SharingError("Shared asset is unavailable.")

        file_path = get_asset_path(asset)

        record_shared_download(shared_link)

        AuditLogger.log_activity(
            action="SHARED_ASSET_DOWNLOADED",
            description="A shared digital asset was downloaded.",
            resource_type="asset",
            resource_id=asset.id
        )

        return send_file(
            file_path,
            as_attachment=True,
            download_name=asset.original_filename
        )

    except SharingError:
        flash(
            "The sharing link is unavailable.",
            "danger"
        )

        return redirect(url_for("index"))


# REVOKE SHARING LINK
@sharing_bp.route("/revoke/<int:link_id>", methods=["POST"])
@login_required
def revoke_link(link_id):

    try:
        revoke_shared_link(
            link_id=link_id,
            owner_id=current_user.id
        )

        AuditLogger.log_activity(
            action="SHARED_LINK_REVOKED",
            description="A sharing link was revoked.",
            resource_type="shared_link",
            resource_id=link_id
        )

        flash(
            "Sharing link revoked successfully.",
            "success"
        )

    except SharingError as error:
        flash(str(error), "danger")

    except Exception:
        flash(
            "Unable to revoke sharing link.",
            "danger"
        )

    return redirect(url_for("sharing.shared_assets"))
