from flask import Blueprint, request, jsonify, g
from database import get_db_connection, query_all, query_one
from utils.decorators import role_required
from utils.validators import validate_required

review_bp = Blueprint("reviews", __name__, url_prefix="/api/reviews")


@review_bp.route("", methods=["POST"])
@role_required("customer")
def create_review():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["booking_id", "rating"])
    if err:
        return jsonify({"error": err}), 400

    rating = int(data["rating"])
    if rating < 1 or rating > 5:
        return jsonify({"error": "Rating must be between 1 and 5."}), 400

    booking = query_one("SELECT * FROM bookings WHERE booking_id = %s", (data["booking_id"],))
    if not booking:
        return jsonify({"error": "Booking not found."}), 404
    if booking["customer_id"] != g.current_user["user_id"]:
        return jsonify({"error": "You can only review your own bookings."}), 403
    if booking["status"] != "Completed":
        return jsonify({"error": "You can only review completed bookings."}), 400

    existing = query_one("SELECT review_id FROM reviews WHERE booking_id = %s", (booking["booking_id"],))
    if existing:
        return jsonify({"error": "You have already reviewed this booking."}), 409

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO reviews (booking_id, customer_id, worker_id, rating, comment)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (booking["booking_id"], g.current_user["user_id"], booking["worker_id"], rating, str(data.get("comment") or "").strip()),
        )
        review_id = cursor.lastrowid
        cursor.execute(
            """
            UPDATE workers w
            SET
                w.rating_avg = (SELECT ROUND(AVG(rating), 2) FROM reviews WHERE worker_id = %s),
                w.total_reviews = (SELECT COUNT(*) FROM reviews WHERE worker_id = %s)
            WHERE w.worker_id = %s
            """,
            (booking["worker_id"], booking["worker_id"], booking["worker_id"]),
        )
        conn.commit()
        return jsonify({"message": "Thank you for your review!", "review_id": review_id}), 201
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


@review_bp.route("/worker/<int:worker_id>", methods=["GET"])
def get_worker_reviews(worker_id):
    rows = query_all(
        """
        SELECT r.*, u.full_name AS customer_name
        FROM reviews r
        JOIN users u ON r.customer_id = u.user_id
        WHERE r.worker_id = %s
        ORDER BY r.created_at DESC
        """,
        (worker_id,),
    )
    return jsonify({"reviews": rows}), 200


@review_bp.route("/featured", methods=["GET"])
def featured_reviews():
    rows = query_all(
        """
        SELECT r.rating, r.comment, r.created_at, u.full_name AS customer_name, u.city,
               wu.full_name AS worker_name, s.category
        FROM reviews r
        JOIN users u ON r.customer_id = u.user_id
        JOIN bookings b ON r.booking_id = b.booking_id
        JOIN services s ON b.service_id = s.service_id
        JOIN workers w ON r.worker_id = w.worker_id
        JOIN users wu ON w.user_id = wu.user_id
        WHERE r.rating >= 4
        ORDER BY r.created_at DESC
        LIMIT 6
        """
    )
    return jsonify({"reviews": rows}), 200
