
from flask import (
    Blueprint,
    request,
    jsonify,
    flash,
    redirect,
    url_for
)

from flask_login import current_user, login_required

from ..models import Asset, BlockchainTransaction
from ..extensions import db
from ..audit_logger import AuditLogger


blockchain_bp = Blueprint(
    "blockchain",
    __name__,
    url_prefix="/blockchain"
)


# VIEW BLOCKCHAIN TRANSACTIONS
@blockchain_bp.route("/transactions")
@login_required
def transactions():

    records = BlockchainTransaction.query.order_by(
        BlockchainTransaction.created_at.desc()
    ).limit(100).all()

    return jsonify({
        "success": True,
        "transactions": [
            {
                "id": record.id,
                "asset_id": record.asset_id,
                "transaction_hash": record.transaction_hash,
                "transaction_status": record.transaction_status,
                "network": record.network,
                "created_at": record.created_at.isoformat()
            }
            for record in records
        ]
    })


# RECORD ASSET ACTIVITY
@blockchain_bp.route(
    "/record-activity/<int:asset_id>",
    methods=["POST"]
)
@login_required
def record_asset_activity(asset_id):

    asset = Asset.query.filter_by(
        id=asset_id,
        status="active"
    ).first()

    if not asset:
        return jsonify({
            "success": False,
            "message": "Asset not found."
        }), 404

    if (
        asset.owner_id != current_user.id
        and current_user.role != "admin"
    ):
        return jsonify({
            "success": False,
            "message": "Permission denied."
        }), 403

    activity = request.form.get(
        "activity",
        "ASSET_ACTIVITY"
    ).strip()

    if not activity or len(activity) > 100:
        return jsonify({
            "success": False,
            "message": "Invalid activity description."
        }), 400

    # This endpoint records a request for blockchain processing.
    # It does not claim that a real blockchain transaction occurred.

    AuditLogger.log_activity(
        action="BLOCKCHAIN_ACTIVITY_REQUESTED",
        description=(
            f"Blockchain activity requested: {activity}"
        ),
        resource_type="asset",
        resource_id=asset_id
    )

    return jsonify({
        "success": True,
        "message": "Activity recorded in the application audit log.",
        "blockchain_submitted": False,
        "transaction_type": "Not yet submitted",
        "asset_id": asset_id,
        "activity": activity
    }), 202


# VERIFY A TRANSACTION RECORD
@blockchain_bp.route(
    "/verify/<int:transaction_id>",
    methods=["GET"]
)
@login_required
def verify_transaction(transaction_id):

    transaction = db.session.get(
        BlockchainTransaction,
        transaction_id
    )

    if not transaction:
        return jsonify({
            "success": False,
            "message": "Transaction record not found."
        }), 404

    asset = db.session.get(
        Asset,
        transaction.asset_id
    )

    if (
        not asset
        or (
            asset.owner_id != current_user.id
            and current_user.role != "admin"
        )
    ):
        return jsonify({
            "success": False,
            "message": "You cannot access this transaction."
        }), 403

    is_simulated = (
        transaction.network == "local-simulation"
    )

    return jsonify({
        "success": True,
        "transaction_id": transaction.id,
        "transaction_hash": transaction.transaction_hash,
        "status": transaction.transaction_status,
        "network": transaction.network,
        "is_simulated": is_simulated,
        "verification_type": (
            "Database record inspection"
            if is_simulated
            else "Requires blockchain service verification"
        ),
        "real_on_chain_verified": False
    })


# BLOCKCHAIN MODULE INFORMATION
@blockchain_bp.route("/status")
@login_required
def blockchain_status():

    return jsonify({
        "module": "SecureVault Blockchain Access Control",
        "status": "Application interface active",
        "blockchain_service_connected": False,
        "real_transactions_enabled": False,
        "simulation_supported": True,
        "message": (
            "Real blockchain connectivity will be configured "
            "through the blockchain service."
        )
    })
