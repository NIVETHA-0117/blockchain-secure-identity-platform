
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import current_user, login_required

from ..authentication import (
    register_user,
    authenticate_user,
    logout_current_user,
    AuthenticationError
)

from ..audit_logger import AuditLogger


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth"
)


# USER REGISTRATION
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if password != confirm_password:
            flash("Passwords do not match.", "danger")

            return render_template("register.html")

        try:
            user = register_user(
                username=username,
                email=email,
                password=password
            )

            AuditLogger.log_activity(
                action="USER_REGISTRATION",
                description="New user account registered.",
                user_id=user.id
            )

            flash(
                "Registration successful. Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except AuthenticationError as error:
            flash(str(error), "danger")

        except Exception:
            flash(
                "Registration could not be completed.",
                "danger"
            )

    return render_template("register.html")


# USER LOGIN
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":

        login_identifier = request.form.get(
            "login_identifier", ""
        )

        password = request.form.get("password", "")

        try:
            user = authenticate_user(
                login_identifier,
                password
            )

            AuditLogger.log_activity(
                action="USER_LOGIN",
                description="User logged into SecureVault.",
                user_id=user.id
            )

            flash(
                "Welcome to SecureVault.",
                "success"
            )

            if user.role == "admin":
                return redirect(
                    url_for("dashboard.admin_dashboard")
                )

            return redirect(
                url_for("dashboard.dashboard")
            )

        except AuthenticationError:
            AuditLogger.log_security_event(
                event_type="FAILED_LOGIN",
                description="An unsuccessful login attempt occurred.",
                severity="medium"
            )

            flash(
                "Invalid username or password.",
                "danger"
            )

        except Exception:
            flash(
                "Login could not be completed.",
                "danger"
            )

    return render_template("login.html")


# USER LOGOUT
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    user_id = current_user.id

    try:
        AuditLogger.log_activity(
            action="USER_LOGOUT",
            description="User logged out of SecureVault.",
            user_id=user_id
        )

        logout_current_user()

        flash(
            "You have successfully logged out.",
            "success"
        )

    except Exception:
        logout_current_user()

        flash(
            "Your session has been closed.",
            "info"
        )

    return redirect(url_for("auth.login"))


# AUTHENTICATION STATUS
@auth_bp.route("/status")
@login_required
def authentication_status():

    return {
        "authenticated": True,
        "username": current_user.username,
        "role": current_user.role,
        "active": current_user.is_active
    }
