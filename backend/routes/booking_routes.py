from flask import Blueprint, request, jsonify, g
from database import get_db_connection, query_all, query_one
from models.booking_model import get_booking_detail
from models.service_model import get_service_by_id
from models.worker_model import get_worker_by_id, get_worker_by_user_id
from services.notification_service import create_notification
from utils.decorators import token_required, role_required
from utils.validators import validate_required, parse_date

booking_bp = Blueprint("bookings", __name__, url_prefix="/api/bookings")

VALID_STATUSES = ("Pending", "Accepted", "Rejected", "In Progress", "Completed", "Cancelled")


@booking_bp.route("", methods=["POST"])
@role_required("customer")
def create_booking():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["service_id", "worker_id", "booking_date", "booking_time", "service_address"])
    if err:
        return jsonify({"error": err}), 400

    b_date, d_err = parse_date(data["booking_date"])
    if d_err:
        return jsonify({"error": d_err}), 400

    svc = get_service_by_id(data["service_id"])
    if not svc or not svc["is_active"]:
        return jsonify({"error": "Selected service is not available."}), 404

    worker = get_worker_by_id(data["worker_id"])
    if not worker or worker["verification_status"] != "verified":
        return jsonify({"error": "Selected worker is not available or not verified."}), 404

    # Prevent duplicate active booking for same customer, worker, date, time
    dup = query_one(
        """
        SELECT booking_id FROM bookings
        WHERE customer_id = %s AND worker_id = %s AND booking_date = %s AND booking_time = %s
          AND status IN ('Pending', 'Accepted', 'In Progress')
        """,
        (g.current_user["user_id"], worker["worker_id"], b_date, data["booking_time"]),
    )
    if dup:
        return jsonify({"error": "You already have an active booking with this worker at that date and time."}), 409

    estimated = float(data.get("estimated_amount") or svc["base_price"])

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO bookings (
                customer_id, worker_id, service_id, booking_date, booking_time,
                service_address, latitude, longitude, requirements, estimated_amount, status
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
            """,
            (
                g.current_user["user_id"],
                worker["worker_id"],
                svc["service_id"],
                b_date,
                str(data["booking_time"]).strip(),
                str(data["service_address"]).strip(),
                float(data.get("latitude") or g.current_user.get("latitude") or 12.9716),
                float(data.get("longitude") or g.current_user.get("longitude") or 77.5946),
                str(data.get("requirements") or "").strip(),
                estimated,
            ),
        )
        booking_id = cursor.lastrowid
        cursor.execute(
            """
            INSERT INTO booking_status_history (booking_id, old_status, new_status, changed_by, notes)
            VALUES (%s, NULL, 'Pending', %s, 'Booking submitted by customer')
            """,
            (booking_id, g.current_user["user_id"]),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    create_notification(
        worker["user_id"],
        "New Job Request",
        f"{g.current_user['full_name']} requested {svc['title']} on {b_date}.",
        "booking",
        booking_id,
    )

    return jsonify({"message": "Booking created successfully.", "booking": get_booking_detail(booking_id)}), 201


@booking_bp.route("", methods=["GET"])
@token_required
def list_bookings():
    role = g.current_user["role"]
    uid = g.current_user["user_id"]

    base_sql = """
        SELECT b.*, s.title AS service_title, s.category AS service_category,
               cu.full_name AS customer_name, wu.full_name AS worker_name,
               p.payment_status, r.review_id
        FROM bookings b
        JOIN services s ON b.service_id = s.service_id
        JOIN users cu ON b.customer_id = cu.user_id
        JOIN workers w ON b.worker_id = w.worker_id
        JOIN users wu ON w.user_id = wu.user_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
        LEFT JOIN reviews r ON b.booking_id = r.booking_id
    """
    if role == "customer":
        rows = query_all(base_sql + " WHERE b.customer_id = %s ORDER BY b.created_at DESC", (uid,))
    elif role == "worker":
        worker = get_worker_by_user_id(uid)
        rows = query_all(base_sql + " WHERE b.worker_id = %s ORDER BY b.created_at DESC", (worker["worker_id"],)) if worker else []
    else:
        rows = query_all(base_sql + " ORDER BY b.created_at DESC")

    return jsonify({"bookings": rows}), 200


@booking_bp.route("/<int:booking_id>", methods=["GET"])
@token_required
def get_booking(booking_id):
    booking = get_booking_detail(booking_id)
    if not booking:
        return jsonify({"error": "Booking not found."}), 404

    role = g.current_user["role"]
    uid = g.current_user["user_id"]
    if role == "customer" and booking["customer_id"] != uid:
        return jsonify({"error": "Unauthorized access to this booking."}), 403
    if role == "worker" and booking["worker_user_id"] != uid:
        return jsonify({"error": "Unauthorized access to this booking."}), 403

    history = query_all(
        """
        SELECT h.*, u.full_name AS changed_by_name
        FROM booking_status_history h
        JOIN users u ON h.changed_by = u.user_id
        WHERE h.booking_id = %s
        ORDER BY h.changed_at ASC
        """,
        (booking_id,),
    )
    return jsonify({"booking": booking, "history": history}), 200


@booking_bp.route("/<int:booking_id>/status", methods=["PUT"])
@token_required
def update_booking_status(booking_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    if new_status not in VALID_STATUSES:
        return jsonify({"error": f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}"}), 400

    booking = get_booking_detail(booking_id)
    if not booking:
        return jsonify({"error": "Booking not found."}), 404

    role = g.current_user["role"]
    uid = g.current_user["user_id"]

    # Role-based authorization for booking status transitions
    if role == "customer":
        if booking["customer_id"] != uid:
            return jsonify({"error": "Unauthorized."}), 403
        if new_status != "Cancelled" or booking["status"] not in ("Pending", "Accepted"):
            return jsonify({"error": "Customers can only cancel Pending or Accepted bookings."}), 403
    elif role == "worker":
        if booking["worker_user_id"] != uid:
            return jsonify({"error": "Unauthorized."}), 403
        if new_status not in ("Accepted", "Rejected", "In Progress", "Completed"):
            return jsonify({"error": "Workers can only set Accepted, Rejected, In Progress, or Completed."}), 403
    elif role != "admin":
        return jsonify({"error": "Unauthorized."}), 403

    old_status = booking["status"]
    if old_status == new_status:
        return jsonify({"message": "Status unchanged.", "booking": booking}), 200

    final_amt = booking["final_amount"] or booking["estimated_amount"]
    if data.get("final_amount"):
        final_amt = float(data["final_amount"])

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if new_status == "Completed":
            cursor.execute(
                "UPDATE bookings SET status = %s, final_amount = %s WHERE booking_id = %s",
                (new_status, final_amt, booking_id),
            )
            cursor.execute(
                "UPDATE workers SET completed_jobs = completed_jobs + 1 WHERE worker_id = %s",
                (booking["worker_id"],),
            )
        else:
            cursor.execute("UPDATE bookings SET status = %s WHERE booking_id = %s", (new_status, booking_id))

        cursor.execute(
            """
            INSERT INTO booking_status_history (booking_id, old_status, new_status, changed_by, notes)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (booking_id, old_status, new_status, uid, str(data.get("notes") or f"Status updated to {new_status}").strip()),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    notify_user_id = booking["customer_id"] if role in ("worker", "admin") else booking["worker_user_id"]
    create_notification(
        notify_user_id,
        f"Booking #{booking_id} {new_status}",
        f"Your booking for {booking['service_title']} is now {new_status}.",
        "booking",
        booking_id,
    )

    return jsonify({"message": f"Booking status updated to {new_status}.", "booking": get_booking_detail(booking_id)}), 200
