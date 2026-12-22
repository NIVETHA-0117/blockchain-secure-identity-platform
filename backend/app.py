<<<<<<< HEAD

=======
>>>>>>> origin/main
import os
import uuid
import hashlib
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template_string, request, redirect,
    url_for, session, flash, send_from_directory
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# ---------------- CONFIGURATION ----------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "securevault-demo-secret")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "txt", "docx"}

users = {}
assets = []
activities = []

# ---------------- INITIAL ADMIN ----------------

admin_username = os.getenv("ADMIN_USERNAME", "admin")
admin_password = os.getenv("ADMIN_PASSWORD", "Admin@123")

users[admin_username] = {
    "username": admin_username,
    "password": generate_password_hash(admin_password),
    "role": "admin",
    "created": datetime.now().strftime("%d %b %Y")
}

# ---------------- HTML DESIGN ----------------

BASE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | SecureVault</title>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css" rel="stylesheet">

<style>
:root {
 --bg:#080b18;
 --panel:#11162a;
 --panel2:#171e35;
 --purple:#8b5cf6;
 --blue:#4f8cff;
 --text:#f4f5ff;
 --muted:#969fbb;
 --border:rgba(255,255,255,.09);
}

* {box-sizing:border-box;margin:0;padding:0}

body {
 font-family:Inter,sans-serif;
 background:var(--bg);
 color:var(--text);
}

a {text-decoration:none;color:inherit}

nav {
 height:76px;
 padding:0 7%;
 display:flex;
 align-items:center;
 justify-content:space-between;
 border-bottom:1px solid var(--border);
 background:rgba(8,11,24,.9);
 position:sticky;
 top:0;
 z-index:10;
 backdrop-filter:blur(15px);
}

.logo {
 font-size:23px;
 font-weight:800;
 letter-spacing:-1px;
}

.logo i {color:#a78bfa;margin-right:9px}
.logo span {color:#a78bfa}

.navlinks {
 display:flex;
 gap:28px;
 align-items:center;
 color:#b5bdd2;
 font-size:13px;
}

.navlinks a:hover {color:white}

.btn {
 display:inline-flex;
 align-items:center;
 justify-content:center;
 gap:9px;
 padding:13px 21px;
 border-radius:10px;
 background:linear-gradient(120deg,#7654e8,#4d83ed);
 color:white;
 font-weight:700;
 font-size:13px;
 border:0;
 cursor:pointer;
 transition:.25s;
}

.btn:hover {
 transform:translateY(-2px);
 box-shadow:0 8px 28px #7257e755;
}

.btn-outline {
 background:transparent;
 border:1px solid var(--border);
}

.container {
 width:86%;
 max-width:1200px;
 margin:auto;
}

.hero {
 min-height:590px;
 display:grid;
 grid-template-columns:1.1fr .9fr;
 align-items:center;
 gap:45px;
 padding:65px 0;
}

.tag {
 display:inline-flex;
 gap:9px;
 align-items:center;
 padding:9px 14px;
 border:1px solid #8b5cf655;
 border-radius:30px;
 color:#c5b5ff;
 font-size:11px;
 background:#8b5cf611;
 margin-bottom:25px;
}

.tag i {color:#a78bfa}

h1 {
 font-size:clamp(40px,5vw,66px);
 line-height:1.12;
 letter-spacing:-3px;
 margin-bottom:22px;
}

.gradient {
 background:linear-gradient(90deg,#ad8bff,#69a7ff);
 -webkit-background-clip:text;
 color:transparent;
}

.hero p {
 color:var(--muted);
 line-height:1.9;
 font-size:15px;
 max-width:530px;
}

.hero-buttons {
 display:flex;
 gap:13px;
 margin-top:30px;
 flex-wrap:wrap;
}

.visual {
 height:370px;
 border:1px solid #8b5cf633;
 border-radius:28px;
 background:
 radial-gradient(circle at 50% 45%,#6844b944,transparent 60%),
 linear-gradient(145deg,#171b36,#0d1124);
 display:flex;
 align-items:center;
 justify-content:center;
 position:relative;
 overflow:hidden;
}

.shield {
 width:175px;
 height:175px;
 border-radius:50%;
 background:linear-gradient(145deg,#8259e8,#386fd7);
 display:flex;
 align-items:center;
 justify-content:center;
 box-shadow:0 0 100px #8259e866;
 font-size:75px;
 color:white;
}

.float {
 position:absolute;
 background:#202744;
 border:1px solid var(--border);
 padding:14px 17px;
 border-radius:13px;
 font-size:12px;
 color:#d8dcf0;
}

.f1 {top:45px;left:20px}
.f2 {bottom:50px;right:20px}

.features {padding:75px 0}

.section-title {
 text-align:center;
 font-size:34px;
 letter-spacing:-1px;
}

.section-desc {
 text-align:center;
 color:var(--muted);
 margin:13px auto 40px;
 line-height:1.8;
}

.grid {
 display:grid;
 grid-template-columns:repeat(4,1fr);
 gap:18px;
}

.feature,.card {
 background:linear-gradient(145deg,#151b32,#101527);
 border:1px solid var(--border);
 border-radius:17px;
 padding:24px;
 transition:.25s;
}

.feature:hover {
 transform:translateY(-6px);
 border-color:#8b5cf677;
}

.feature-icon {
 width:48px;
 height:48px;
 border-radius:13px;
 background:#8b5cf622;
 color:#ad91ff;
 display:grid;
 place-items:center;
 font-size:20px;
 margin-bottom:20px;
}

.feature h3 {font-size:15px;margin-bottom:10px}

.feature p {
 font-size:12px;
 color:var(--muted);
 line-height:1.8;
}

.cta {
 padding:45px;
 text-align:center;
 border:1px solid #8b5cf644;
 border-radius:22px;
 background:linear-gradient(120deg,#38246c66,#173b7655);
 margin:20px 0 75px;
}

footer {
 border-top:1px solid var(--border);
 padding:28px 7%;
 color:var(--muted);
 font-size:12px;
 display:flex;
 justify-content:space-between;
 gap:15px;
 flex-wrap:wrap;
}

.auth-wrap {
 min-height:calc(100vh - 76px);
 display:grid;
 place-items:center;
 padding:40px 15px;
}

.auth {
 width:100%;
 max-width:430px;
 background:var(--panel);
 border:1px solid var(--border);
 padding:35px;
 border-radius:20px;
 box-shadow:0 20px 70px #0005;
}

.auth h2 {font-size:25px;margin-bottom:10px}

.sub {
 font-size:12px;
 color:var(--muted);
 line-height:1.7;
 margin-bottom:25px;
}

.field {margin-bottom:17px}

.field label {
 display:block;
 font-size:12px;
 color:#c3c9dc;
 margin-bottom:9px;
}

.field input,.field select {
 width:100%;
 padding:14px;
 border:1px solid var(--border);
 border-radius:9px;
 background:#0b1021;
 color:white;
 outline:none;
}

.field input:focus,.field select:focus {
 border-color:#8b5cf6;
}

.full {width:100%}

.auth-bottom {
 text-align:center;
 color:var(--muted);
 font-size:12px;
 margin-top:22px;
}

.auth-bottom a {color:#b59cff}

.layout {
 display:grid;
 grid-template-columns:245px 1fr;
 min-height:calc(100vh - 76px);
}

.sidebar {
 background:#0c1020;
 border-right:1px solid var(--border);
 padding:25px 17px;
}

.side-label {
 font-size:10px;
 color:#707b9c;
 letter-spacing:1.5px;
 margin:20px 10px 12px;
}

.side-link {
 display:flex;
 gap:13px;
 padding:13px 12px;
 color:#aab3cc;
 border-radius:9px;
 font-size:12px;
 margin-bottom:5px;
}

.side-link:hover,.side-link.active {
 background:#8b5cf622;
 color:#c7b5ff;
}

.main {
 padding:35px;
 min-width:0;
}

.topline {
 display:flex;
 justify-content:space-between;
 align-items:center;
 gap:15px;
 margin-bottom:30px;
 flex-wrap:wrap;
}

.topline h2 {font-size:24px}

.muted {
 color:var(--muted);
 font-size:12px;
 margin-top:7px;
}

.stats {
 display:grid;
 grid-template-columns:repeat(4,1fr);
 gap:16px;
 margin-bottom:25px;
}

.stat {
 background:var(--panel);
 border:1px solid var(--border);
 padding:21px;
 border-radius:14px;
}

.stat-icon {
 color:#a78bfa;
 font-size:19px;
 margin-bottom:17px;
}

.stat strong {
 font-size:26px;
 display:block;
}

.stat small {
 font-size:11px;
 color:var(--muted);
}

.content-grid {
 display:grid;
 grid-template-columns:1.4fr .8fr;
 gap:18px;
}

.card h3 {font-size:15px;margin-bottom:20px}

table {
 width:100%;
 border-collapse:collapse;
 font-size:12px;
}

th {
 text-align:left;
 color:#8f9ab7;
 font-weight:500;
 padding:12px 8px;
}

td {
 padding:14px 8px;
 border-top:1px solid var(--border);
 color:#d4d9e9;
}

.pill {
 padding:6px 9px;
 border-radius:20px;
 background:#22c55e18;
 color:#71e5a1;
 font-size:10px;
}

.activity {
 padding:14px 0;
 border-bottom:1px solid var(--border);
 font-size:12px;
}

.activity small {
 display:block;
 color:var(--muted);
 margin-top:7px;
}

.alert {
 padding:12px 15px;
 background:#8b5cf622;
 color:#d5c5ff;
 border-radius:9px;
 margin:15px auto;
 max-width:600px;
 font-size:12px;
}

.empty {
 text-align:center;
 color:var(--muted);
 padding:25px;
 font-size:12px;
}

.filebox {
 display:flex;
 gap:15px;
 align-items:center;
 justify-content:space-between;
 padding:15px;
 border:1px solid var(--border);
 border-radius:10px;
 margin-bottom:10px;
 font-size:12px;
}

@media(max-width:900px) {
 .grid {grid-template-columns:repeat(2,1fr)}
 .stats {grid-template-columns:repeat(2,1fr)}
}

@media(max-width:650px) {
 nav {padding:0 5%}
 .navlinks {gap:12px;font-size:11px}
 .navlinks .hide {display:none}
 .hero {grid-template-columns:1fr;padding:45px 0}
 .visual {height:260px}
 .container {width:90%}
 .layout {grid-template-columns:1fr}
 .sidebar {display:flex;overflow:auto;padding:10px;gap:5px}
 .side-label {display:none}
 .side-link {white-space:nowrap;margin:0}
 .main {padding:22px 15px}
 .content-grid {grid-template-columns:1fr}
 .grid {grid-template-columns:1fr}
 .stats {grid-template-columns:repeat(2,1fr)}
 .auth {padding:25px}
}
</style>
</head>

<body>

<nav>
<a class="logo" href="/">
<i class="fa-solid fa-shield-halved"></i>Secure<span>Vault</span>
</a>

<div class="navlinks">
<a class="hide" href="/">Home</a>
<a class="hide" href="/#features">Features</a>

{% if session.get('username') %}
<a href="/dashboard">Dashboard</a>
<a class="btn" href="/logout">Logout</a>
{% else %}
<a href="/login">Login</a>
<a class="btn" href="/register">Get Started <i class="fa-solid fa-arrow-right"></i></a>
{% endif %}
</div>
</nav>

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="alert">{{ message }}</div>
{% endfor %}
{% endwith %}

{{ content|safe }}

<footer>
<div>© 2026 SecureVault. Digital trust, reimagined.</div>
<div>Identity · Access Control · Digital Asset Management</div>
</footer>

</body>
</html>
"""

def page(title, content):
    return render_template_string(BASE, title=title, content=content)


# ---------------- ACTIVITY LOG ----------------

def log_activity(message):
    activities.insert(0, {
        "message": message,
        "time": datetime.now().strftime("%d %b %Y, %I:%M %p")
    })


# ---------------- FILE VALIDATION ----------------

def allowed_file(filename):
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# ---------------- LOGIN PROTECTION ----------------

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            flash("Please login to continue.")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


# ---------------- ROLE PROTECTION ----------------

def role_required(role):
    def decorator(fn):

        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            if session.get("role") != role:
                flash("You don't have permission to access this page.")
                return redirect(url_for("dashboard"))

            return fn(*args, **kwargs)

        # Keep the original view function name so url_for("upload")
        # and url_for("admin_dashboard") continue to work correctly.

        return wrapper

    return decorator


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():

    content = """
    <div class="container">

    <section class="hero">

    <div>
    <div class="tag">
    <i class="fa-solid fa-circle-check"></i>
    NEXT-GENERATION DIGITAL SECURITY
    </div>

    <h1>
    Your Digital Assets.<br>
    <span class="gradient">Your Control.</span><br>
    Your Security.
    </h1>

    <p>
    Take control of your digital identity and assets with a smarter
    platform for secure access, transparent permissions and trusted
    digital management.
    </p>

    <div class="hero-buttons">
    <a href="/register" class="btn">
    Get Started <i class="fa-solid fa-arrow-right"></i>
    </a>

    <a href="#features" class="btn btn-outline">
    Explore Features
    </a>
    </div>

    <p style="margin-top:23px;font-size:11px">
    <i class="fa-solid fa-lock" style="color:#a78bfa"></i>
    Designed for secure digital asset management
    </p>
    </div>

    <div class="visual">
    <div class="float f1">
    <i class="fa-solid fa-fingerprint"></i>
    Identity Protected
    </div>

    <div class="shield">
    <i class="fa-solid fa-shield-halved"></i>
    </div>

    <div class="float f2">
    <i class="fa-solid fa-link"></i>
    Trusted Access
    </div>
    </div>

    </section>

    <section class="features" id="features">

    <div class="section-title">
    Security That Works <span class="gradient">For You</span>
    </div>

    <p class="section-desc">
    Everything you need to manage your digital world with confidence.
    </p>

    <div class="grid">

    <div class="feature">
    <div class="feature-icon"><i class="fa-solid fa-fingerprint"></i></div>
    <h3>Identity Management</h3>
    <p>Manage user identities and maintain secure account access.</p>
    </div>

    <div class="feature">
    <div class="feature-icon"><i class="fa-solid fa-user-shield"></i></div>
    <h3>Smart Access Control</h3>
    <p>Role-based permissions for controlled digital access.</p>
    </div>

    <div class="feature">
    <div class="feature-icon"><i class="fa-solid fa-cubes"></i></div>
    <h3>Blockchain Ready</h3>
    <p>Designed to support transparent and verifiable blockchain records.</p>
    </div>

    <div class="feature">
    <div class="feature-icon"><i class="fa-solid fa-folder-open"></i></div>
    <h3>Asset Management</h3>
    <p>Organize and manage your important digital documents.</p>
    </div>

    </div>
    </section>

    <section class="cta">
    <h2 style="font-size:28px;margin-bottom:12px">
    Ready to secure your digital world?
    </h2>

    <p style="color:#aab3cc;font-size:13px;margin-bottom:23px">
    Start managing your digital assets with SecureVault.
    </p>

    <a href="/register" class="btn">
    Create Your Account <i class="fa-solid fa-arrow-right"></i>
    </a>
    </section>

    </div>
    """

    return page("Home", content)


# ---------------- REGISTRATION ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "user")
        invite = request.form.get("invite", "")

        if not username or len(password) < 8:
            flash("Enter a username and password with at least 8 characters.")
            return redirect(url_for("register"))

        if username in users:
            flash("Username already exists.")
            return redirect(url_for("register"))

        if role not in ("user", "admin"):
            flash("Invalid account type.")
            return redirect(url_for("register"))

        if role == "admin":
            invite_code = os.getenv("ADMIN_INVITE_CODE", "")

            if not invite_code or invite != invite_code:
                flash("A valid administrator invitation code is required.")
                return redirect(url_for("register"))

        users[username] = {
            "username": username,
            "password": generate_password_hash(password),
            "role": role,
            "created": datetime.now().strftime("%d %b %Y")
        }

        log_activity(f"New {role} account registered: {username}")

        flash("Account created successfully. Please login.")
        return redirect(url_for("login"))

    content = """
    <div class="auth-wrap">
    <div class="auth">

    <div class="logo" style="margin-bottom:25px">
    <i class="fa-solid fa-shield-halved"></i>Secure<span>Vault</span>
    </div>

    <h2>Create your account</h2>

    <p class="sub">
    Join SecureVault and take control of your digital assets.
    </p>

    <form method="POST">

    <div class="field">
    <label>USERNAME</label>
    <input name="username" required placeholder="Enter your username">
    </div>

    <div class="field">
    <label>PASSWORD</label>
    <input name="password" type="password" required minlength="8"
    placeholder="Minimum 8 characters">
    </div>

    <div class="field">
    <label>ACCOUNT TYPE</label>
    <select name="role" id="role" onchange="toggleInvite()">
    <option value="user">User Account</option>
    <option value="admin">Administrator Account</option>
    </select>
    </div>

    <div class="field" id="inviteBox" style="display:none">
    <label>ADMIN INVITATION CODE</label>
    <input name="invite" placeholder="Enter admin invitation code">
    </div>

    <button class="btn full" type="submit">
    Create Account <i class="fa-solid fa-arrow-right"></i>
    </button>

    </form>

    <div class="auth-bottom">
    Already have an account? <a href="/login">Sign in</a>
    </div>

    </div>
    </div>

    <script>
    function toggleInvite(){
        document.getElementById('inviteBox').style.display =
        document.getElementById('role').value === 'admin'
        ? 'block' : 'none';
    }
    </script>
    """

    return page("Register", content)


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = users.get(username)

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["username"] = username
            session["role"] = user["role"]

            log_activity(f"{username} logged in")

            return redirect(url_for("dashboard"))

        flash("Incorrect username or password.")
        return redirect(url_for("login"))

    content = """
    <div class="auth-wrap">
    <div class="auth">

    <div class="logo" style="margin-bottom:25px">
    <i class="fa-solid fa-shield-halved"></i>Secure<span>Vault</span>
    </div>

    <h2>Welcome back</h2>

    <p class="sub">
    Sign in to access your secure digital workspace.
    </p>

    <form method="POST">

    <div class="field">
    <label>USERNAME</label>
    <input name="username" required placeholder="Your username">
    </div>

    <div class="field">
    <label>PASSWORD</label>
    <input name="password" type="password" required placeholder="Your password">
    </div>

    <button class="btn full" type="submit">
    Sign In <i class="fa-solid fa-arrow-right"></i>
    </button>

    </form>

    <div class="auth-bottom">
    New to SecureVault? <a href="/register">Create account</a>
    </div>

    </div>
    </div>
    """

    return page("Login", content)


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():

    username = session["username"]
    role = session["role"]

    if role == "admin":
        return redirect(url_for("admin_dashboard"))

    own_assets = [a for a in assets if a["owner"] == username]

    file_rows = ""

    for asset in own_assets:
        file_rows += f"""
        <div class="filebox">
        <span>
        <i class="fa-solid fa-file" style="color:#a78bfa;margin-right:10px"></i>
        {asset["filename"]}
        </span>
        <a href="/download/{asset["id"]}" class="pill">Download</a>
        </div>
        """

    if not file_rows:
        file_rows = '<div class="empty">No files uploaded yet. Upload your first asset.</div>'

    content = f"""
    <div class="layout">

    <aside class="sidebar">
    <div class="side-label">WORKSPACE</div>

    <a class="side-link active" href="/dashboard">
    <i class="fa-solid fa-house"></i> Overview
    </a>

    <a class="side-link" href="/upload">
    <i class="fa-solid fa-cloud-arrow-up"></i> Upload Assets
    </a>

    <a class="side-link" href="#files">
    <i class="fa-solid fa-folder"></i> My Files
    </a>

    <div class="side-label">ACCOUNT</div>

    <a class="side-link" href="/logout">
    <i class="fa-solid fa-right-from-bracket"></i> Logout
    </a>
    </aside>

    <main class="main">

    <div class="topline">
    <div>
    <h2>Welcome back, {username} 👋</h2>
    <p class="muted">Your personal digital security workspace.</p>
    </div>

    <a href="/upload" class="btn">
    <i class="fa-solid fa-plus"></i> Upload Asset
    </a>
    </div>

    <div class="stats">

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-folder"></i></div>
    <strong>{len(own_assets)}</strong>
    <small>Total Assets</small>
    </div>

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-shield-halved"></i></div>
    <strong>Active</strong>
    <small>Account Status</small>
    </div>

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-user-lock"></i></div>
    <strong>User</strong>
    <small>Access Role</small>
    </div>

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-link"></i></div>
    <strong>Ready</strong>
    <small>Blockchain Integration</small>
    </div>

    </div>

    <div class="content-grid">

    <div class="card" id="files">
    <h3>
    <i class="fa-solid fa-folder-open" style="color:#a78bfa"></i>
    Your Digital Assets
    </h3>
    {file_rows}
    </div>

    <div class="card">
    <h3>Security Overview</h3>

    <div class="activity">
    <i class="fa-solid fa-lock" style="color:#a78bfa"></i>
    Account Authentication
    <small>Your account uses password hashing.</small>
    </div>

    <div class="activity">
    <i class="fa-solid fa-user-shield" style="color:#a78bfa"></i>
    Role-Based Access
    <small>Your workspace is restricted by role.</small>
    </div>

    <div class="activity">
    <i class="fa-solid fa-file-shield" style="color:#a78bfa"></i>
    File Management
    <small>Upload and manage permitted files.</small>
    </div>

    </div>

    </div>
    </main>
    </div>
    """

    return page("User Dashboard", content)


# ---------------- UPLOAD ASSET ----------------

@app.route("/upload", methods=["GET", "POST"])
@role_required("user")
def upload():

    if request.method == "POST":

        file = request.files.get("file")

        if not file or not file.filename:
            flash("Please select a file.")
            return redirect(url_for("upload"))

        if not allowed_file(file.filename):
            flash("This file type is not allowed.")
            return redirect(url_for("upload"))

        original = secure_filename(file.filename)
        unique_name = str(uuid.uuid4()) + "_" + original

        path = os.path.join(UPLOAD_FOLDER, unique_name)

        file.save(path)

        with open(path, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()

        assets.append({
            "id": unique_name,
            "filename": original,
            "stored": unique_name,
            "owner": session["username"],
            "hash": file_hash,
            "created": datetime.now().strftime("%d %b %Y")
        })

        log_activity(f"{session['username']} uploaded {original}")

        flash("Asset uploaded successfully.")

        return redirect(url_for("dashboard"))

    content = """
    <div class="auth-wrap">
    <div class="auth">

    <h2>
    <i class="fa-solid fa-cloud-arrow-up" style="color:#a78bfa"></i>
    Upload Asset
    </h2>

    <p class="sub">
    Add a digital document to your SecureVault workspace.
    Maximum file size: 10 MB.
    </p>

    <form method="POST" enctype="multipart/form-data">

    <div class="field">
    <label>SELECT FILE</label>
    <input type="file" name="file" required>
    </div>

    <p class="muted" style="margin-bottom:20px">
    Allowed: PDF, PNG, JPG, JPEG, TXT, DOCX
    </p>

    <button class="btn full" type="submit">
    Upload Securely <i class="fa-solid fa-arrow-up"></i>
    </button>

    </form>

    <div class="auth-bottom">
    <a href="/dashboard">Back to Dashboard</a>
    </div>

    </div>
    </div>
    """

    return page("Upload Asset", content)


# ---------------- DOWNLOAD ASSET ----------------

@app.route("/download/<asset_id>")
@login_required
def download(asset_id):

    asset = next(
        (a for a in assets if a["id"] == asset_id),
        None
    )

    if not asset:
        flash("File not found.")
        return redirect(url_for("dashboard"))

    if (
        session["role"] != "admin"
        and asset["owner"] != session["username"]
    ):
        flash("Access denied.")
        return redirect(url_for("dashboard"))

    return send_from_directory(
        UPLOAD_FOLDER,
        asset["stored"],
        as_attachment=True,
        download_name=asset["filename"]
    )


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin")
@role_required("admin")
def admin_dashboard():

    total_users = len(users)
    total_assets = len(assets)

    user_rows = ""

    for u in users.values():
        user_rows += f"""
        <tr>
        <td>{u["username"]}</td>
        <td><span class="pill">{u["role"].title()}</span></td>
        <td>{u["created"]}</td>
        </tr>
        """

    asset_rows = ""

    for a in assets:
        asset_rows += f"""
        <tr>
        <td>{a["filename"]}</td>
        <td>{a["owner"]}</td>
        <td>{a["created"]}</td>
        <td><a class="pill" href="/download/{a["id"]}">Download</a></td>
        </tr>
        """

    if not asset_rows:
        asset_rows = '<tr><td colspan="4">No uploaded assets.</td></tr>'

    log_rows = ""

    for activity in activities[:8]:
        log_rows += f"""
        <div class="activity">
        <i class="fa-solid fa-circle-check" style="color:#a78bfa"></i>
        {activity["message"]}
        <small>{activity["time"]}</small>
        </div>
        """

    if not log_rows:
        log_rows = '<div class="empty">No activities recorded yet.</div>'

    content = f"""
    <div class="layout">

    <aside class="sidebar">

    <div class="side-label">ADMINISTRATION</div>

    <a class="side-link active" href="/admin">
    <i class="fa-solid fa-chart-pie"></i> Overview
    </a>

    <a class="side-link" href="#users">
    <i class="fa-solid fa-users"></i> Users
    </a>

    <a class="side-link" href="#assets">
    <i class="fa-solid fa-folder"></i> Digital Assets
    </a>

    <a class="side-link" href="#activity">
    <i class="fa-solid fa-clock-rotate-left"></i> Activity Logs
    </a>

    <div class="side-label">ACCOUNT</div>

    <a class="side-link" href="/logout">
    <i class="fa-solid fa-right-from-bracket"></i> Logout
    </a>

    </aside>

    <main class="main">

    <div class="topline">
    <div>
    <h2>Admin Control Center</h2>
    <p class="muted">Monitor your SecureVault platform.</p>
    </div>

    <span class="pill">Administrator Access</span>
    </div>

    <div class="stats">

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-users"></i></div>
    <strong>{total_users}</strong>
    <small>Registered Users</small>
    </div>

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-folder-open"></i></div>
    <strong>{total_assets}</strong>
    <small>Digital Assets</small>
    </div>

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-shield-halved"></i></div>
    <strong>Active</strong>
    <small>Platform Status</small>
    </div>

    <div class="stat">
    <div class="stat-icon"><i class="fa-solid fa-list-check"></i></div>
    <strong>{len(activities)}</strong>
    <small>Recorded Activities</small>
    </div>

    </div>

    <div class="card" id="users" style="margin-bottom:18px">
    <h3>
    <i class="fa-solid fa-users" style="color:#a78bfa"></i>
    Registered Accounts
    </h3>

    <table>
    <tr><th>Username</th><th>Role</th><th>Created</th></tr>
    {user_rows}
    </table>
    </div>

    <div class="card" id="assets" style="margin-bottom:18px">
    <h3>
    <i class="fa-solid fa-folder" style="color:#a78bfa"></i>
    Digital Asset Monitor
    </h3>

    <table>
    <tr><th>File</th><th>Owner</th><th>Date</th><th>Action</th></tr>
    {asset_rows}
    </table>
    </div>

    <div class="card" id="activity">
    <h3>
    <i class="fa-solid fa-clock-rotate-left" style="color:#a78bfa"></i>
    Recent Activity
    </h3>
    {log_rows}
    </div>

    </main>
    </div>
    """

    return page("Admin Dashboard", content)


# ---------------- LOGOUT ----------------

@app.route("/logout")
@login_required
def logout():

    username = session.get("username")

    log_activity(f"{username} logged out")

    session.clear()

    flash("You have successfully logged out.")

    return redirect(url_for("home"))


# ---------------- ERROR HANDLERS ----------------

@app.errorhandler(413)
def too_large(error):

    flash("File too large. Maximum allowed size is 10 MB.")

    return redirect(url_for("upload"))


@app.errorhandler(404)
def not_found(error):

    return page("Not Found", """
    <div class="auth-wrap">
    <div class="auth" style="text-align:center">
    <h1 class="gradient">404</h1>
    <h2>Page not found</h2>
    <p class="sub">The page you're looking for doesn't exist.</p>
    <a class="btn" href="/">Return Home</a>
    </div>
    </div>
    """), 404


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
<<<<<<< HEAD
    app.run(debug=True)
=======
    app.run(debug=True)
>>>>>>> origin/main
