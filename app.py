"""
app.py - Flask backend for Student Stress Predictor
=======================================================
HOW TO RUN:
  1. Open PowerShell and cd into your Mini_Project folder
  2. Install dependencies (once):
       pip install flask flask-cors scikit-learn pandas werkzeug
  3. Run:
       python app.py
  4. Open browser at:
       http://127.0.0.1:5000
"""

import os
import sys
import pickle

from flask import Flask, request, jsonify, session, redirect, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

# ── All files live in the same directory as this script ──────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from db import init_db, create_user, get_user_by_email, \
               get_user_by_id, save_stress_log, get_stress_history
from train_model import load_model

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder=BASE_DIR)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

CORS(app, supports_credentials=True, origins=["*"])

# ── Google OAuth (optional) ───────────────────────────────────────────────────
GOOGLE_CLIENT_ID     = os.environ.get("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
GOOGLE_OAUTH_ENABLED = bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)

if GOOGLE_OAUTH_ENABLED:
    from flask_dance.contrib.google import make_google_blueprint, google as google_oauth
    google_bp = make_google_blueprint(
        client_id=GOOGLE_CLIENT_ID,
        client_secret=GOOGLE_CLIENT_SECRET,
        scope=["openid", "https://www.googleapis.com/auth/userinfo.email",
               "https://www.googleapis.com/auth/userinfo.profile"],
        redirect_to="google_callback"
    )
    app.register_blueprint(google_bp, url_prefix="/login")
    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

# ── Init database and ML model ────────────────────────────────────────────────
init_db()
model = load_model()

STRESS_LABELS = {1: "Low", 2: "Medium", 3: "High"}

def stress_label(level):
    return STRESS_LABELS.get(int(level), "Unknown")

def current_user_id():
    return session.get("user_id")

def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user_id():
            return jsonify({"error": "Not authenticated"}), 401
        return fn(*args, **kwargs)
    return wrapper


# ── Serve frontend HTML files ─────────────────────────────────────────────────

@app.route("/")
def serve_login():
    """Serve login.html at the root URL."""
    return send_from_directory(BASE_DIR, "login.html")

@app.route("/index.html")
def serve_index():
    """Serve the dashboard."""
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/script.js")
def serve_script():
    """Serve the shared JS file."""
    return send_from_directory(BASE_DIR, "script.js")


# ── /register ─────────────────────────────────────────────────────────────────
@app.route("/register", methods=["POST"])
def register():
    data     = request.get_json(force=True)
    email    = (data.get("email") or "").strip().lower()
    password = data.get("password", "")
    name     = data.get("name", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    uid = create_user(email=email, password_hash=generate_password_hash(password), name=name)
    if uid is None:
        return jsonify({"error": "Email already registered"}), 409

    session["user_id"] = uid
    return jsonify({"message": "Registration successful", "user_id": uid}), 201


# ── /login ─────────────────────────────────────────────────────────────────────
@app.route("/login", methods=["POST"])
def login():
    data     = request.get_json(force=True)
    email    = (data.get("email") or "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = get_user_by_email(email)
    if not user or not user.get("password_hash"):
        return jsonify({"error": "Invalid email or password"}), 401
    if not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    session["user_id"] = user["id"]
    return jsonify({
        "message": "Login successful",
        "user_id": user["id"],
        "email":   user["email"],
        "name":    user.get("name", "")
    })


# ── /logout ────────────────────────────────────────────────────────────────────
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


# ── /google-login ──────────────────────────────────────────────────────────────
@app.route("/google-login", methods=["GET"])
def google_login():
    if not GOOGLE_OAUTH_ENABLED:
        return jsonify({"error": "Google OAuth is not configured on this server"}), 501
    return redirect("/login/google")


# ── /me ────────────────────────────────────────────────────────────────────────
@app.route("/me", methods=["GET"])
@login_required
def me():
    user = get_user_by_id(current_user_id())
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({
        "user_id": user["id"],
        "email":   user["email"],
        "name":    user.get("name", "")
    })


# ── /predict ───────────────────────────────────────────────────────────────────
@app.route("/predict", methods=["POST"])
@login_required
def predict():
    data = request.get_json(force=True)
    try:
        sleep        = float(data["sleep"])
        study        = float(data["study"])
        exercise     = float(data["exercise"])
        social_media = float(data["social_media"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Provide numeric values for sleep, study, exercise, social_media"}), 400

    import pandas as pd
    features = pd.DataFrame([[sleep, study, exercise, social_media]],
                            columns=["sleep", "study", "exercise", "social_media"])
    level = int(model.predict(features)[0])
    label = stress_label(level)

    save_stress_log(current_user_id(), sleep, study, exercise, social_media, level, label)

    return jsonify({"stress_level": level, "stress_label": label})


# ── /save-data ─────────────────────────────────────────────────────────────────
@app.route("/save-data", methods=["POST"])
@login_required
def save_data():
    data = request.get_json(force=True)
    try:
        sleep        = float(data["sleep"])
        study        = float(data["study"])
        exercise     = float(data["exercise"])
        social_media = float(data["social_media"])
        level        = int(data["stress_level"])
        label        = data.get("stress_label", stress_label(level))
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Missing or invalid fields"}), 400

    log_id = save_stress_log(current_user_id(), sleep, study, exercise, social_media, level, label)
    return jsonify({"message": "Saved", "log_id": log_id})


# ── /get-history ───────────────────────────────────────────────────────────────
@app.route("/get-history", methods=["GET"])
@login_required
def get_history():
    history = get_stress_history(current_user_id(), limit=20)
    return jsonify({"history": history})


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  Student Stress Predictor — Flask backend")
    print("")
    print("  Open this in your browser:")
    print("  >>> http://127.0.0.1:5000 <<<")
    print("")
    print("  DO NOT open login.html directly as a file.")
    print("=" * 55)
    app.run(debug=True, port=5000)