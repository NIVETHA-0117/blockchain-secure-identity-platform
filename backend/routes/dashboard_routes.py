
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for
)

from flask_login import login_required, current_user

from ..analytics import SecureVaultAnalytics
from ..monitoring import SecurityMonitoring

from ..models import (
    Asset,
    AccessRequest,
    AuditLog,
    SecurityEvent
)


dashboard_bp = Blueprint(
    "dashboard",
    __name__
)


# PUBLIC LANDING PAGE
@dashboard_bp.route("/")
def index():

    if current_user.is_authenticated:
        return redirect(
            url_for("dashboard.dashboard")
        )

    return render_template("index.html")


# USER DASHBOARD
@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    user_assets = Asset.query.filter_by(
        owner_id=current_user.id,
        status="active"
    ).order_by(
        Asset.created_at.desc()
    ).limit(10).all()

    asset_statistics = (
        SecureVaultAnalytics.get_user_asset_statistics(
            current_user.id
        )
    )

    activity_statistics = (
        SecureVaultAnalytics.get_user_activity_statistics(
            current_user.id
        )
    )

    pending_requests = AccessRequest.query.filter_by(
        requester_id=current_user.id,
        request_status="pending"
    ).count()

    recent_logs = AuditLog.query.filter_by(
        user_id=current_user.id
    ).order_by(
        AuditLog.created_at.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        user=current_user,
        assets=user_assets,
        asset_statistics=asset_statistics,
        activity_statistics=activity_statistics,
        pending_requests=pending_requests,
        recent_logs=recent_logs
    )


# ADMIN DASHBOARD
@dashboard_bp.route("/admin/dashboard")
@login_required
def admin_dashboard():

    if current_user.role != "admin":
        return redirect(
            url_for("dashboard.dashboard")
        )

    system_statistics = (
        SecureVaultAnalytics.get_system_overview()
    )

    security_statistics = (
        SecurityMonitoring.generate_monitoring_summary()
    )

    recent_events = SecurityEvent.query.order_by(
        SecurityEvent.created_at.desc()
    ).limit(10).all()

    recent_logs = AuditLog.query.order_by(
        AuditLog.created_at.desc()
    ).limit(10).all()

    recent_requests = AccessRequest.query.filter_by(
        request_status="pending"
    ).order_by(
        AccessRequest.created_at.desc()
    ).limit(10).all()

    return render_template(
        "admin_dashboard.html",
        user=current_user,
        statistics=system_statistics,
        security_statistics=security_statistics,
        recent_events=recent_events,
        recent_logs=recent_logs,
        recent_requests=recent_requests
    )


# SECURITY MONITORING PAGE
@dashboard_bp.route("/security-monitoring")
@login_required
def security_monitoring():

    if current_user.role != "admin":
        return redirect(
            url_for("dashboard.dashboard")
        )

    monitoring_data = (
        SecurityMonitoring.generate_monitoring_summary()
    )

    events = SecurityMonitoring.get_recent_events(100)

    return render_template(
        "security_monitoring.html",
        monitoring=monitoring_data,
        events=events
    )


# ANALYTICS PAGE
@dashboard_bp.route("/analytics")
@login_required
def analytics():

    if current_user.role != "admin":
        return redirect(
            url_for("dashboard.dashboard")
        )

    analytics_data = (
        SecureVaultAnalytics.generate_dashboard_analytics()
    )

    return render_template(
        "analytics.html",
        analytics=analytics_data
    )


# AUDIT LOGS PAGE
@dashboard_bp.route("/audit-logs")
@login_required
def audit_logs():

    if current_user.role != "admin":
        return redirect(
            url_for("dashboard.dashboard")
        )

    logs = AuditLog.query.order_by(
        AuditLog.created_at.desc()
    ).limit(200).all()

    return render_template(
        "audit_logs.html",
        logs=logs
    )
