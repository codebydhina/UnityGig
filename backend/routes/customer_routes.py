from flask import Blueprint, request, jsonify, g
from database import query_all, query_one, execute_write, get_db_connection
from services.matching_service import find_matching_workers
from utils.decorators import role_required, token_required
from utils.validators import validate_required

customer_bp = Blueprint("customer", __name__, url_prefix="/api/customer")


@customer_bp.route("/dashboard", methods=["GET"])
@role_required("customer")
def customer_dashboard():
    cid = g.current_user["user_id"]
    bookings = query_all(
        """
        SELECT b.*, s.title AS service_title, s.category AS service_category,
               wu.full_name AS worker_name, w.profile_photo AS worker_photo,
               p.payment_status, r.review_id
        FROM bookings b
        JOIN services s ON b.service_id = s.service_id
        JOIN workers w ON b.worker_id = w.worker_id
        JOIN users wu ON w.user_id = wu.user_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
        LEFT JOIN reviews r ON b.booking_id = r.booking_id
        WHERE b.customer_id = %s
        ORDER BY b.created_at DESC
        """,
        (cid,),
    )
    pools = query_all(
        """
        SELECT cp.*, s.title AS service_title,
               EXISTS(SELECT 1 FROM pool_members pm WHERE pm.pool_id = cp.pool_id AND pm.customer_id = %s) AS is_member
        FROM community_pools cp
        JOIN services s ON cp.service_id = s.service_id
        WHERE cp.status IN ('open', 'finalized', 'in_progress')
        ORDER BY cp.target_date ASC
        LIMIT 6
        """,
        (cid,),
    )
    nearby_workers = find_matching_workers(
        customer_lat=g.current_user.get("latitude") or 12.9716,
        customer_lon=g.current_user.get("longitude") or 77.5946,
        limit=4,
    )
    unread_notif = query_one(
        "SELECT COUNT(*) AS cnt FROM notifications WHERE user_id = %s AND is_read = FALSE",
        (cid,),
    )
    return jsonify(
        {
            "bookings": bookings,
            "pools": pools,
            "nearby_workers": nearby_workers,
            "unread_notifications": unread_notif["cnt"] if unread_notif else 0,
        }
    ), 200


@customer_bp.route("/complaints", methods=["GET"])
@token_required
def list_my_complaints():
    rows = query_all(
        "SELECT * FROM complaints WHERE user_id = %s ORDER BY created_at DESC",
        (g.current_user["user_id"],),
    )
    return jsonify({"complaints": rows}), 200


@customer_bp.route("/complaints", methods=["POST"])
@token_required
def submit_complaint():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["subject", "description"])
    if err:
        return jsonify({"error": err}), 400
    cid = execute_write(
        "INSERT INTO complaints (user_id, booking_id, subject, description) VALUES (%s, %s, %s, %s)",
        (g.current_user["user_id"], data.get("booking_id") or None, str(data["subject"]).strip(), str(data["description"]).strip()),
    )
    return jsonify({"message": "Complaint submitted to cooperative support.", "complaint_id": cid}), 201


@customer_bp.route("/votes", methods=["GET"])
@token_required
def list_votes():
    votes = query_all("SELECT * FROM cooperative_votes ORDER BY created_at DESC")
    for v in votes:
        v["options"] = query_all(
            "SELECT option_id, option_text, vote_count FROM vote_options WHERE vote_id = %s",
            (v["vote_id"],),
        )
        resp = query_one(
            "SELECT option_id FROM vote_responses WHERE vote_id = %s AND user_id = %s",
            (v["vote_id"], g.current_user["user_id"]),
        )
        v["user_voted_option_id"] = resp["option_id"] if resp else None
    return jsonify({"votes": votes}), 200


@customer_bp.route("/votes/<int:vote_id>/cast", methods=["POST"])
@token_required
def cast_vote(vote_id):
    data = request.get_json(silent=True) or {}
    option_id = data.get("option_id")
    if not option_id:
        return jsonify({"error": "option_id is required."}), 400

    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT status FROM cooperative_votes WHERE vote_id = %s", (vote_id,))
        vote = cursor.fetchone()
        if not vote or vote["status"] != "active":
            return jsonify({"error": "Vote is not active."}), 400

        cursor.execute(
            "SELECT response_id FROM vote_responses WHERE vote_id = %s AND user_id = %s",
            (vote_id, g.current_user["user_id"]),
        )
        if cursor.fetchone():
            return jsonify({"error": "You have already voted on this proposal."}), 409

        cursor.execute(
            "INSERT INTO vote_responses (vote_id, option_id, user_id) VALUES (%s, %s, %s)",
            (vote_id, option_id, g.current_user["user_id"]),
        )
        cursor.execute(
            "UPDATE vote_options SET vote_count = vote_count + 1 WHERE option_id = %s AND vote_id = %s",
            (option_id, vote_id),
        )
        conn.commit()
        return jsonify({"message": "Your cooperative vote has been recorded."}), 200
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
