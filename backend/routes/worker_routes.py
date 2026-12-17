from flask import Blueprint, request, jsonify, g
from database import query_all, query_one, execute_write
from models.worker_model import get_worker_by_user_id, get_worker_by_id, get_worker_skills
from models.payment_model import get_worker_earnings_summary
from services.matching_service import find_matching_workers
from utils.decorators import role_required

worker_bp = Blueprint("worker", __name__, url_prefix="/api/workers")


@worker_bp.route("", methods=["GET"])
def list_workers():
    smart_match = request.args.get("smart_match", "0") == "1"
    category = request.args.get("category")
    skill = request.args.get("skill")
    location = request.args.get("location")
    lat = request.args.get("lat", 12.9716)
    lon = request.args.get("lon", 77.5946)

    if smart_match:
        workers = find_matching_workers(
            category=category,
            required_skill=skill,
            customer_lat=float(lat),
            customer_lon=float(lon),
            limit=12,
        )
        return jsonify({"workers": workers, "matching_mode": "SmartSkill"}), 200

    sql = """
        SELECT w.worker_id, w.user_id, u.full_name, u.city, w.bio, w.experience_years,
               w.service_categories, w.service_location, w.availability_status,
               w.verification_status, w.profile_photo, w.hourly_rate,
               w.rating_avg, w.total_reviews, w.completed_jobs
        FROM workers w
        JOIN users u ON w.user_id = u.user_id
        WHERE u.is_active = TRUE AND w.verification_status = 'verified'
    """
    params = []
    if category:
        sql += " AND w.service_categories LIKE %s"
        params.append(f"%{category}%")
    if location:
        sql += " AND (w.service_location LIKE %s OR u.city LIKE %s)"
        params.extend([f"%{location}%", f"%{location}%"])
    sql += " ORDER BY w.rating_avg DESC, w.completed_jobs DESC"
    workers = query_all(sql, tuple(params))
    for w in workers:
        w["skills"] = [s["skill_name"] for s in get_worker_skills(w["worker_id"])]
    return jsonify({"workers": workers}), 200


@worker_bp.route("/<int:worker_id>", methods=["GET"])
def get_worker_profile(worker_id):
    w = get_worker_by_id(worker_id)
    if not w:
        return jsonify({"error": "Worker not found."}), 404

    # Never expose verification document filename or private email/phone on public profile
    public_profile = {
        "worker_id": w["worker_id"],
        "full_name": w["full_name"],
        "city": w["city"],
        "bio": w["bio"],
        "experience_years": w["experience_years"],
        "service_categories": w["service_categories"],
        "service_location": w["service_location"],
        "availability_status": w["availability_status"],
        "verification_status": w["verification_status"],
        "profile_photo": w["profile_photo"],
        "hourly_rate": float(w["hourly_rate"]),
        "rating_avg": float(w["rating_avg"]),
        "total_reviews": w["total_reviews"],
        "completed_jobs": w["completed_jobs"],
        "skills": get_worker_skills(worker_id),
    }
    reviews = query_all(
        """
        SELECT r.review_id, r.rating, r.comment, r.created_at, u.full_name AS customer_name
        FROM reviews r
        JOIN users u ON r.customer_id = u.user_id
        WHERE r.worker_id = %s
        ORDER BY r.created_at DESC
        """,
        (worker_id,),
    )
    return jsonify({"worker": public_profile, "reviews": reviews}), 200


@worker_bp.route("/profile", methods=["PUT"])
@role_required("worker")
def update_worker_profile():
    worker = get_worker_by_user_id(g.current_user["user_id"])
    if not worker:
        return jsonify({"error": "Worker profile not found."}), 404

    data = request.get_json(silent=True) or {}
    avail = data.get("availability_status", worker["availability_status"])
    if avail not in ("available", "busy", "offline"):
        return jsonify({"error": "Invalid availability status."}), 400

    execute_write(
        """
        UPDATE workers
        SET bio = %s, service_categories = %s, service_location = %s,
            availability_status = %s, hourly_rate = %s, experience_years = %s
        WHERE worker_id = %s
        """,
        (
            str(data.get("bio", worker["bio"]) or "").strip(),
            str(data.get("service_categories", worker["service_categories"])).strip(),
            str(data.get("service_location", worker["service_location"])).strip(),
            avail,
            float(data.get("hourly_rate", worker["hourly_rate"])),
            int(data.get("experience_years", worker["experience_years"])),
            worker["worker_id"],
        ),
    )
    updated = get_worker_by_user_id(g.current_user["user_id"])
    return jsonify({"message": "Worker profile updated.", "worker": updated}), 200


@worker_bp.route("/requests", methods=["GET"])
@role_required("worker")
def worker_requests():
    worker = get_worker_by_user_id(g.current_user["user_id"])
    if not worker:
        return jsonify({"error": "Worker profile not found."}), 404

    bookings = query_all(
        """
        SELECT b.*, s.title AS service_title, s.category AS service_category,
               cu.full_name AS customer_name, cu.phone AS customer_phone,
               p.payment_status, p.worker_net_amount
        FROM bookings b
        JOIN services s ON b.service_id = s.service_id
        JOIN users cu ON b.customer_id = cu.user_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
        WHERE b.worker_id = %s
        ORDER BY b.created_at DESC
        """,
        (worker["worker_id"],),
    )
    return jsonify({"requests": bookings}), 200


@worker_bp.route("/dashboard", methods=["GET"])
@role_required("worker")
def worker_dashboard():
    worker = get_worker_by_user_id(g.current_user["user_id"])
    if not worker:
        return jsonify({"error": "Worker profile not found."}), 404

    wid = worker["worker_id"]
    totals, history = get_worker_earnings_summary(wid)
    jobs = query_all(
        """
        SELECT b.*, s.title AS service_title, s.category AS service_category,
               cu.full_name AS customer_name, cu.phone AS customer_phone,
               p.payment_status
        FROM bookings b
        JOIN services s ON b.service_id = s.service_id
        JOIN users cu ON b.customer_id = cu.user_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
        WHERE b.worker_id = %s
        ORDER BY b.created_at DESC
        """,
        (wid,),
    )
    reviews = query_all(
        """
        SELECT r.*, u.full_name AS customer_name
        FROM reviews r
        JOIN users u ON r.customer_id = u.user_id
        WHERE r.worker_id = %s
        ORDER BY r.created_at DESC
        LIMIT 5
        """,
        (wid,),
    )
    unread_notif = query_one(
        "SELECT COUNT(*) AS cnt FROM notifications WHERE user_id = %s AND is_read = FALSE",
        (g.current_user["user_id"],),
    )
    return jsonify(
        {
            "worker": worker,
            "earnings_summary": totals,
            "earnings_history": history,
            "jobs": jobs,
            "reviews": reviews,
            "unread_notifications": unread_notif["cnt"] if unread_notif else 0,
        }
    ), 200
