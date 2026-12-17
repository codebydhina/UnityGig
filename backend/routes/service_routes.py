from flask import Blueprint, request, jsonify
from database import execute_write, query_one
from models.service_model import list_services, get_service_by_id
from utils.decorators import role_required
from utils.validators import validate_required, parse_positive_float

service_bp = Blueprint("services", __name__, url_prefix="/api/services")


@service_bp.route("", methods=["GET"])
def get_services():
    category = request.args.get("category")
    search = request.args.get("search")
    max_price = request.args.get("max_price")
    max_p = float(max_price) if max_price else None
    services = list_services(category=category, search=search, max_price=max_p)
    return jsonify({"services": services}), 200


@service_bp.route("/<int:service_id>", methods=["GET"])
def get_service(service_id):
    svc = get_service_by_id(service_id)
    if not svc:
        return jsonify({"error": "Service not found."}), 404
    return jsonify({"service": svc}), 200


@service_bp.route("", methods=["POST"])
@role_required("admin")
def create_service():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["title", "category", "description", "base_price"])
    if err:
        return jsonify({"error": err}), 400
    price, p_err = parse_positive_float(data["base_price"], "base_price")
    if p_err:
        return jsonify({"error": p_err}), 400

    sid = execute_write(
        """
        INSERT INTO services (title, category, description, base_price, estimated_duration_mins, image_url)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            str(data["title"]).strip(),
            str(data["category"]).strip(),
            str(data["description"]).strip(),
            price,
            int(data.get("estimated_duration_mins") or 60),
            data.get("image_url") or None,
        ),
    )
    return jsonify({"message": "Service created.", "service": get_service_by_id(sid)}), 201


@service_bp.route("/<int:service_id>", methods=["PUT"])
@role_required("admin")
def update_service(service_id):
    svc = get_service_by_id(service_id)
    if not svc:
        return jsonify({"error": "Service not found."}), 404
    data = request.get_json(silent=True) or {}
    execute_write(
        """
        UPDATE services
        SET title = %s, category = %s, description = %s, base_price = %s,
            estimated_duration_mins = %s, is_active = %s
        WHERE service_id = %s
        """,
        (
            str(data.get("title", svc["title"])).strip(),
            str(data.get("category", svc["category"])).strip(),
            str(data.get("description", svc["description"])).strip(),
            float(data.get("base_price", svc["base_price"])),
            int(data.get("estimated_duration_mins", svc["estimated_duration_mins"])),
            bool(data.get("is_active", svc["is_active"])),
            service_id,
        ),
    )
    return jsonify({"message": "Service updated.", "service": get_service_by_id(service_id)}), 200


@service_bp.route("/<int:service_id>", methods=["DELETE"])
@role_required("admin")
def delete_service(service_id):
    svc = get_service_by_id(service_id)
    if not svc:
        return jsonify({"error": "Service not found."}), 404
    execute_write("UPDATE services SET is_active = FALSE WHERE service_id = %s", (service_id,))
    return jsonify({"message": "Service deactivated."}), 200


@service_bp.route("/stats/public", methods=["GET"])
def public_platform_stats():
    stats = query_one(
        """
        SELECT
            (SELECT COUNT(*) FROM users WHERE role = 'customer') AS total_customers,
            (SELECT COUNT(*) FROM workers WHERE verification_status = 'verified') AS verified_workers,
            (SELECT COUNT(*) FROM bookings WHERE status = 'Completed') AS completed_bookings,
            (SELECT COUNT(*) FROM community_pools WHERE status IN ('open', 'finalized', 'in_progress')) AS active_pools,
            (SELECT COALESCE(SUM(worker_net_amount), 0) FROM payments WHERE payment_status = 'completed') AS total_worker_earnings
        """
    )
    return jsonify({"stats": stats}), 200
