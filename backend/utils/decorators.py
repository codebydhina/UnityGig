from functools import wraps
from flask import request, jsonify, g
import jwt
from config import Config
from database import query_one


def decode_token(token):
    return jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authentication token is missing."}), 401

        token = auth_header.split(" ", 1)[1].strip()
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Session expired. Please log in again."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid authentication token."}), 401

        user = query_one(
            """
            SELECT user_id, full_name, email, phone, role, address, city, latitude, longitude, is_active
            FROM users
            WHERE user_id = %s
            """,
            (payload.get("user_id"),),
        )
        if not user or not user["is_active"]:
            return jsonify({"error": "User account not found or deactivated."}), 401

        g.current_user = user
        return f(*args, **kwargs)

    return decorated


def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(*args, **kwargs):
            if g.current_user["role"] not in allowed_roles:
                return jsonify({"error": "You do not have permission to perform this action."}), 403
            return f(*args, **kwargs)

        return decorated

    return decorator
