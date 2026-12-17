from flask import Blueprint, jsonify, g
from database import query_all, execute_write
from utils.decorators import token_required

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notification_bp.route("", methods=["GET"])
@token_required
def list_notifications():
    rows = query_all(
        "SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 30",
        (g.current_user["user_id"],),
    )
    unread_count = sum(1 for r in rows if not r["is_read"])
    return jsonify({"notifications": rows, "unread_count": unread_count}), 200


@notification_bp.route("/<int:notification_id>/read", methods=["PUT"])
@token_required
def mark_read(notification_id):
    execute_write(
        "UPDATE notifications SET is_read = TRUE WHERE notification_id = %s AND user_id = %s",
        (notification_id, g.current_user["user_id"]),
    )
    return jsonify({"message": "Notification marked as read."}), 200


@notification_bp.route("/read-all", methods=["PUT"])
@token_required
def mark_all_read():
    execute_write(
        "UPDATE notifications SET is_read = TRUE WHERE user_id = %s",
        (g.current_user["user_id"],),
    )
    return jsonify({"message": "All notifications marked as read."}), 200
