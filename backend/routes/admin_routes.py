from flask import Blueprint, request, jsonify, g
from database import query_one, query_all, execute_write, get_db_connection
from services.notification_service import create_notification
from services.payment_service import get_commission_rate
from utils.decorators import role_required
from utils.validators import validate_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@role_required("admin")
def admin_dashboard():
    metrics = query_one(
        """
        SELECT
            (SELECT COUNT(*) FROM users WHERE role = 'customer') AS total_customers,
            (SELECT COUNT(*) FROM workers) AS total_workers,
            (SELECT COUNT(*) FROM workers WHERE verification_status = 'verified') AS verified_workers,
            (SELECT COUNT(*) FROM workers WHERE verification_status = 'pending') AS pending_verifications,
            (SELECT COUNT(*) FROM bookings WHERE status IN ('Pending', 'Accepted', 'In Progress')) AS active_bookings,
            (SELECT COUNT(*) FROM bookings WHERE status = 'Completed') AS completed_bookings,
            (SELECT COUNT(*) FROM payments WHERE payment_status = 'completed') AS total_transactions,
            (SELECT COALESCE(SUM(platform_fee), 0) FROM payments WHERE payment_status = 'completed') AS platform_earnings,
            (SELECT COALESCE(SUM(amount), 0) FROM payments WHERE payment_status = 'completed') AS gross_volume,
            (SELECT COUNT(*) FROM community_pools WHERE status IN ('open', 'finalized', 'in_progress')) AS active_pools,
            (SELECT COUNT(*) FROM complaints WHERE status IN ('open', 'in_review')) AS open_complaints
        """
    )
    category_breakdown = query_all(
        """
        SELECT s.category, COUNT(b.booking_id) AS booking_count
        FROM services s
        LEFT JOIN bookings b ON s.service_id = b.service_id
        GROUP BY s.category
        ORDER BY booking_count DESC
        """
    )
    return jsonify(
        {
            "metrics": metrics,
            "commission_rate": get_commission_rate(),
            "category_breakdown": category_breakdown,
        }
    ), 200


@admin_bp.route("/users", methods=["GET"])
@role_required("admin")
def list_users():
    users = query_all(
        """
        SELECT user_id, full_name, email, phone, role, address, city, is_active, created_at
        FROM users
        ORDER BY created_at DESC
        """
    )
    return jsonify({"users": users}), 200


@admin_bp.route("/users/<int:user_id>/toggle-active", methods=["PUT"])
@role_required("admin")
def toggle_user_active(user_id):
    if user_id == g.current_user["user_id"]:
        return jsonify({"error": "Cannot deactivate your own admin account."}), 400
    user = query_one("SELECT user_id, is_active FROM users WHERE user_id = %s", (user_id,))
    if not user:
        return jsonify({"error": "User not found."}), 404
    new_state = not bool(user["is_active"])
    execute_write("UPDATE users SET is_active = %s WHERE user_id = %s", (new_state, user_id))
    return jsonify({"message": f"User {'activated' if new_state else 'deactivated'}.", "is_active": new_state}), 200


@admin_bp.route("/workers", methods=["GET"])
@role_required("admin")
def list_all_workers():
    workers = query_all(
        """
        SELECT w.*, u.full_name, u.email, u.phone, u.city, u.is_active
        FROM workers w
        JOIN users u ON w.user_id = u.user_id
        ORDER BY FIELD(w.verification_status, 'pending', 'verified', 'rejected'), w.created_at DESC
        """
    )
    return jsonify({"workers": workers}), 200


@admin_bp.route("/workers/<int:worker_id>/verify", methods=["PUT"])
@role_required("admin")
def verify_worker(worker_id):
    data = request.get_json(silent=True) or {}
    status = data.get("verification_status")
    if status not in ("verified", "rejected", "pending"):
        return jsonify({"error": "verification_status must be verified, rejected, or pending."}), 400

    worker = query_one("SELECT worker_id, user_id FROM workers WHERE worker_id = %s", (worker_id,))
    if not worker:
        return jsonify({"error": "Worker not found."}), 404

    execute_write("UPDATE workers SET verification_status = %s WHERE worker_id = %s", (status, worker_id))
    create_notification(
        worker["user_id"],
        f"Verification Status: {status.title()}",
        f"Your UnityGig worker verification status has been updated to '{status}'.",
        "verification",
        worker_id,
    )
    return jsonify({"message": f"Worker verification updated to {status}."}), 200


@admin_bp.route("/bookings", methods=["GET"])
@role_required("admin")
def list_all_bookings():
    rows = query_all(
        """
        SELECT b.*, s.title AS service_title, s.category,
               cu.full_name AS customer_name, wu.full_name AS worker_name,
               p.payment_status
        FROM bookings b
        JOIN services s ON b.service_id = s.service_id
        JOIN users cu ON b.customer_id = cu.user_id
        JOIN workers w ON b.worker_id = w.worker_id
        JOIN users wu ON w.user_id = wu.user_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
        ORDER BY b.created_at DESC
        """
    )
    return jsonify({"bookings": rows}), 200


@admin_bp.route("/complaints", methods=["GET"])
@role_required("admin")
def list_complaints():
    rows = query_all(
        """
        SELECT c.*, u.full_name AS user_name, u.email AS user_email
        FROM complaints c
        JOIN users u ON c.user_id = u.user_id
        ORDER BY c.created_at DESC
        """
    )
    return jsonify({"complaints": rows}), 200


@admin_bp.route("/complaints/<int:complaint_id>", methods=["PUT"])
@role_required("admin")
def update_complaint(complaint_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status", "resolved")
    if status not in ("open", "in_review", "resolved", "dismissed"):
        return jsonify({"error": "Invalid complaint status."}), 400
    execute_write(
        "UPDATE complaints SET status = %s, admin_notes = %s WHERE complaint_id = %s",
        (status, str(data.get("admin_notes") or "").strip(), complaint_id),
    )
    return jsonify({"message": "Complaint updated."}), 200


@admin_bp.route("/votes", methods=["POST"])
@role_required("admin")
def create_vote():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["title", "description", "options"])
    if err:
        return jsonify({"error": err}), 400
    options = [str(o).strip() for o in data["options"] if str(o).strip()]
    if len(options) < 2:
        return jsonify({"error": "At least 2 vote options are required."}), 400

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO cooperative_votes (title, description, created_by, status, closes_at)
            VALUES (%s, %s, %s, 'active', %s)
            """,
            (str(data["title"]).strip(), str(data["description"]).strip(), g.current_user["user_id"], data.get("closes_at") or None),
        )
        vote_id = cursor.lastrowid
        for opt in options:
            cursor.execute("INSERT INTO vote_options (vote_id, option_text) VALUES (%s, %s)", (vote_id, opt))
        conn.commit()
        return jsonify({"message": "Cooperative vote created.", "vote_id": vote_id}), 201
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


@admin_bp.route("/settings/commission", methods=["PUT"])
@role_required("admin")
def update_commission():
    data = request.get_json(silent=True) or {}
    try:
        rate = float(data.get("commission_rate"))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid commission rate."}), 400
    if rate < 0 or rate > 30:
        return jsonify({"error": "Cooperative commission rate must be between 0% and 30%."}), 400

    execute_write(
        """
        INSERT INTO platform_settings (setting_key, setting_value)
        VALUES ('commission_rate', %s)
        ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value)
        """,
        (f"{rate:.2f}",),
    )
    return jsonify({"message": f"FairPay commission rate updated to {rate:.2f}%.", "commission_rate": rate}), 200
