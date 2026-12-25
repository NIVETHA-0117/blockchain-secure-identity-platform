@admin_bp.route("/")
@login_required
def admin_dashboard():

    access_error = admin_required()

    if access_error:
        return access_error

    users_count = User.query.count()
    assets_count = Asset.query.count()
    events_count = SecurityEvent.query.count()
    logs_count = AuditLog.query.count()

    return render_template(
        "admin_dashboard.html",
        users_count=users_count,
        assets_count=assets_count,
        events_count=events_count,
        logs_count=logs_count
    )