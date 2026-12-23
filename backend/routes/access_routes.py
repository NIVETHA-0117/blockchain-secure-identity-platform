
from datetime import datetime, timezone

from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import current_user, login_required

from ..extensions import db
from ..models import Asset, AccessRequest, User
from ..authorization import grant_asset_permission
from ..audit_logger import AuditLogger


access_bp = Blueprint(
    "access",
    __name__,
    url_prefix="/access"
)


# SUBMIT AN ACCESS REQUEST
@access_bp.route("/request/<int:asset_id>", methods=["POST"])
@login_required
def request_access(asset_id):

    asset = Asset.query.filter_by(
        id=asset_id,
        status="active"
    ).first()

    if not asset:
        flash("Asset not found.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    if asset.owner_id == current_user.id:
        flash("You already own this asset.", "info")
        return redirect(url_for("assets.assets"))

    permission_type = request.form.get(
        "permission_type",
        "view"
    )

    reason = request.form.get("reason", "").strip()

    if permission_type not in {"view", "download", "edit"}:
        flash("Invalid permission requested.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    if len(reason) > 500:
        flash("Request reason is too long.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    existing_request = AccessRequest.query.filter_by(
        asset_id=asset_id,
        requester_id=current_user.id,
        request_status="pending"
    ).first()

    if existing_request:
        flash("You already have a pending request.", "warning")
        return redirect(url_for("dashboard.dashboard"))

    access_request = AccessRequest(
        asset_id=asset_id,
        requester_id=current_user.id,
        permission_requested=permission_type,
        reason=reason,
        request_status="pending"
    )

    try:
        db.session.add(access_request)
        db.session.commit()

        AuditLogger.log_activity(
            action="ACCESS_REQUEST_SUBMITTED",
            description="User requested access to a digital asset.",
            resource_type="asset",
            resource_id=asset_id
        )

        flash(
            "Access request submitted successfully.",
            "success"
        )

    except Exception:
        db.session.rollback()
        flash(
            "Unable to submit access request.",
            "danger"
        )

    return redirect(url_for("dashboard.dashboard"))


# VIEW REQUESTS FOR ASSET OWNERS
@access_bp.route("/requests")
@login_required
def view_requests():

    requests = AccessRequest.query.join(
        Asset,
        AccessRequest.asset_id == Asset.id
    ).filter(
        Asset.owner_id == current_user.id
    ).order_by(
        AccessRequest.created_at.desc()
    ).all()

    return {
        "success": True,
        "requests": [
            {
                "id": item.id,
                "asset_id": item.asset_id,
                "requester_id": item.requester_id,
                "requester": (
                    db.session.get(User, item.requester_id).username
                    if db.session.get(User, item.requester_id)
                    else "Unknown"
                ),
                "permission": item.permission_requested,
                "reason": item.reason,
                "status": item.request_status,
                "created_at": item.created_at.isoformat()
            }
            for item in requests
        ]
    }


# APPROVE ACCESS REQUEST
@access_bp.route("/approve/<int:request_id>", methods=["POST"])
@login_required
def approve_request(request_id):

    access_request = db.session.get(
        AccessRequest,
        request_id
    )

    if not access_request:
        flash("Access request not found.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    asset = db.session.get(
        Asset,
        access_request.asset_id
    )

    if (
        not asset
        or asset.owner_id != current_user.id
        or asset.status != "active"
    ):
        flash("You cannot approve this request.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    if access_request.request_status != "pending":
        flash("This request has already been reviewed.", "warning")
        return redirect(url_for("dashboard.dashboard"))

    try:
        grant_asset_permission(
            asset_id=asset.id,
            target_user_id=access_request.requester_id,
            permission_type=access_request.permission_requested,
            granted_by=current_user
        )

        access_request.request_status = "approved"
        access_request.reviewed_by = current_user.id
        access_request.reviewed_at = datetime.now(timezone.utc)

        db.session.commit()

        AuditLogger.log_activity(
            action="ACCESS_REQUEST_APPROVED",
            description="Asset access request approved.",
            resource_type="asset",
            resource_id=asset.id
        )

        flash("Access request approved.", "success")

    except Exception:
        db.session.rollback()
        flash(
            "Unable to approve access request.",
            "danger"
        )

    return redirect(url_for("dashboard.dashboard"))


# REJECT ACCESS REQUEST
@access_bp.route("/reject/<int:request_id>", methods=["POST"])
@login_required
def reject_request(request_id):

    access_request = db.session.get(
        AccessRequest,
        request_id
    )

    if not access_request:
        flash("Access request not found.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    asset = db.session.get(
        Asset,
        access_request.asset_id
    )

    if not asset or asset.owner_id != current_user.id:
        flash("You cannot reject this request.", "danger")
        return redirect(url_for("dashboard.dashboard"))

    if access_request.request_status != "pending":
        flash("This request has already been reviewed.", "warning")
        return redirect(url_for("dashboard.dashboard"))

    access_request.request_status = "rejected"
    access_request.reviewed_by = current_user.id
    access_request.reviewed_at = datetime.now(timezone.utc)

    try:
        db.session.commit()

        AuditLogger.log_activity(
            action="ACCESS_REQUEST_REJECTED",
            description="Asset access request rejected.",
            resource_type="asset",
            resource_id=asset.id
        )

        flash("Access request rejected.", "success")

    except Exception:
        db.session.rollback()
        flash(
            "Unable to reject access request.",
            "danger"
        )

    return redirect(url_for("dashboard.dashboard"))
