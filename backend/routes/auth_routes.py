from datetime import datetime, timedelta, timezone
from flask import Blueprint, request, jsonify, g, current_app
from flask_bcrypt import Bcrypt
import jwt
from config import Config
from database import get_db_connection, execute_write
from models.user_model import find_user_by_email, update_user_profile
from models.worker_model import get_worker_by_user_id, get_worker_skills
from utils.decorators import token_required
from utils.validators import validate_required, is_valid_email, is_valid_phone, is_valid_password

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
bcrypt = Bcrypt()


def _issue_token(user):
    payload = {
        "user_id": user["user_id"],
        "role": user["role"],
        "email": user["email"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["full_name", "email", "phone", "password", "confirm_password", "role", "address"])
    if err:
        return jsonify({"error": err}), 400

    role = str(data["role"]).strip().lower()
    if role not in ("customer", "worker"):
        return jsonify({"error": "Public registration is only available for customer or worker roles."}), 403

    email = str(data["email"]).strip().lower()
    if not is_valid_email(email):
        return jsonify({"error": "Invalid email address format."}), 400
    if not is_valid_phone(data["phone"]):
        return jsonify({"error": "Invalid phone number format."}), 400
    if not is_valid_password(data["password"]):
        return jsonify({"error": "Password must be at least 8 characters long."}), 400
    if data["password"] != data["confirm_password"]:
        return jsonify({"error": "Passwords do not match."}), 400

    if find_user_by_email(email):
        return jsonify({"error": "An account with this email already exists."}), 409

    if role == "worker":
        w_err = validate_required(data, ["service_categories", "service_location"])
        if w_err:
            return jsonify({"error": w_err}), 400

    pw_hash = bcrypt.generate_password_hash(data["password"]).decode("utf-8")
    city = str(data.get("city") or "Bengaluru").strip()
    lat = float(data.get("latitude") or 12.9716)
    lon = float(data.get("longitude") or 77.5946)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO users (full_name, email, phone, password_hash, role, address, city, latitude, longitude)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                str(data["full_name"]).strip(),
                email,
                str(data["phone"]).strip(),
                pw_hash,
                role,
                str(data["address"]).strip(),
                city,
                lat,
                lon,
            ),
        )
        user_id = cursor.lastrowid

        worker_id = None
        if role == "worker":
            exp_years = int(data.get("experience_years") or 0)
            hourly_rate = float(data.get("hourly_rate") or 400.0)
            avail = data.get("availability_status", "available")
            if avail not in ("available", "busy", "offline"):
                avail = "available"
            cursor.execute(
                """
                INSERT INTO workers (
                    user_id, bio, experience_years, service_categories, service_location,
                    availability_status, verification_status, profile_photo, verification_document, hourly_rate
                ) VALUES (%s, %s, %s, %s, %s, %s, 'pending', %s, %s, %s)
                """,
                (
                    user_id,
                    str(data.get("bio") or "Verified community service specialist.").strip(),
                    exp_years,
                    str(data["service_categories"]).strip(),
                    str(data["service_location"]).strip(),
                    avail,
                    str(data.get("profile_photo") or "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=400&q=80").strip(),
                    str(data.get("verification_document") or "pending_upload.pdf").strip(),
                    hourly_rate,
                ),
            )
            worker_id = cursor.lastrowid

            skills_raw = data.get("skills", "")
            skills_list = [s.strip() for s in str(skills_raw).split(",") if s.strip()] if isinstance(skills_raw, str) else list(skills_raw or [])
            for skill_name in skills_list[:10]:
                cursor.execute(
                    """
                    INSERT INTO worker_skills (worker_id, skill_name, proficiency_level, years_experience)
                    VALUES (%s, %s, 'intermediate', %s)
                    """,
                    (worker_id, skill_name, max(1, exp_years)),
                )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    user = find_user_by_email(email)
    token = _issue_token(user)
    return jsonify(
        {
            "message": "Registration successful.",
            "token": token,
            "user": {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "role": user["role"],
                "city": user["city"],
                "worker_id": worker_id,
            },
        }
    ), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["email", "password"])
    if err:
        return jsonify({"error": err}), 400

    email = str(data["email"]).strip().lower()
    user = find_user_by_email(email)
    if not user or not bcrypt.check_password_hash(user["password_hash"], str(data["password"])):
        return jsonify({"error": "Invalid email or password."}), 401

    if not user["is_active"]:
        return jsonify({"error": "This account has been deactivated. Contact support."}), 403

    worker = get_worker_by_user_id(user["user_id"]) if user["role"] == "worker" else None
    token = _issue_token(user)

    return jsonify(
        {
            "message": "Login successful.",
            "token": token,
            "user": {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "phone": user["phone"],
                "role": user["role"],
                "address": user["address"],
                "city": user["city"],
                "worker_id": worker["worker_id"] if worker else None,
                "verification_status": worker["verification_status"] if worker else None,
            },
        }
    ), 200


@auth_bp.route("/profile", methods=["GET"])
@token_required
def get_profile():
    user = dict(g.current_user)
    if user["role"] == "worker":
        worker = get_worker_by_user_id(user["user_id"])
        if worker:
            worker["skills"] = get_worker_skills(worker["worker_id"])
            user["worker"] = worker
    return jsonify({"user": user}), 200


@auth_bp.route("/profile", methods=["PUT"])
@token_required
def update_profile():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["full_name", "phone", "address"])
    if err:
        return jsonify({"error": err}), 400
    if not is_valid_phone(data["phone"]):
        return jsonify({"error": "Invalid phone number."}), 400

    updated = update_user_profile(
        g.current_user["user_id"],
        str(data["full_name"]).strip(),
        str(data["phone"]).strip(),
        str(data["address"]).strip(),
        str(data.get("city") or g.current_user["city"]).strip(),
    )
    return jsonify({"message": "Profile updated successfully.", "user": updated}), 200


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["email", "phone", "new_password", "confirm_password"])
    if err:
        return jsonify({"error": err}), 400
    if data["new_password"] != data["confirm_password"]:
        return jsonify({"error": "Passwords do not match."}), 400
    if not is_valid_password(data["new_password"]):
        return jsonify({"error": "New password must be at least 8 characters."}), 400

    user = find_user_by_email(str(data["email"]).strip().lower())
    if not user or user["phone"].strip() != str(data["phone"]).strip():
        return jsonify({"error": "Email and phone number do not match our records."}), 404

    pw_hash = bcrypt.generate_password_hash(data["new_password"]).decode("utf-8")
    execute_write("UPDATE users SET password_hash = %s WHERE user_id = %s", (pw_hash, user["user_id"]))
    return jsonify({"message": "Password reset successfully. You can now log in."}), 200
