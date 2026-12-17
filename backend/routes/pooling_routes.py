from flask import Blueprint, request, jsonify, g
from database import get_db_connection, query_all
from models.service_model import get_service_by_id
from services.pooling_service import join_pool, leave_pool, finalize_pool
from utils.decorators import token_required, role_required, decode_token
from utils.validators import validate_required, parse_date, parse_positive_float

pooling_bp = Blueprint("pooling", __name__, url_prefix="/api/pools")


def _optional_user_id():
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        try:
            payload = decode_token(auth_header.split(" ", 1)[1].strip())
            return payload.get("user_id")
        except Exception:
            return None
    return None


@pooling_bp.route("", methods=["GET"])
def get_pools():
    uid = _optional_user_id()
    locality = request.args.get("locality")
    category = request.args.get("category")

    sql = """
        SELECT cp.*, s.title AS service_title, u.full_name AS creator_name,
               wu.full_name AS assigned_worker_name
        FROM community_pools cp
        JOIN services s ON cp.service_id = s.service_id
        JOIN users u ON cp.created_by = u.user_id
        LEFT JOIN workers w ON cp.assigned_worker_id = w.worker_id
        LEFT JOIN users wu ON w.user_id = wu.user_id
        WHERE 1=1
    """
    params = []
    if locality:
        sql += " AND cp.locality LIKE %s"
        params.append(f"%{locality}%")
    if category:
        sql += " AND cp.category = %s"
        params.append(category)
    sql += " ORDER BY cp.target_date ASC, cp.created_at DESC"

    pools = query_all(sql, tuple(params))
    member_pool_ids = set()
    if uid:
        m_rows = query_all("SELECT pool_id FROM pool_members WHERE customer_id = %s", (uid,))
        member_pool_ids = {r["pool_id"] for r in m_rows}

    for p in pools:
        p["is_member"] = p["pool_id"] in member_pool_ids
        p["remaining_slots"] = max(0, p["max_participants"] - p["current_participants"])
        p["progress_pct"] = min(100, round((p["current_participants"] / max(1, p["max_participants"])) * 100))

    return jsonify({"pools": pools}), 200


@pooling_bp.route("", methods=["POST"])
@role_required("customer", "admin")
def create_pool():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["title", "service_id", "locality", "target_date", "base_total_cost"])
    if err:
        return jsonify({"error": err}), 400

    svc = get_service_by_id(data["service_id"])
    if not svc:
        return jsonify({"error": "Service not found."}), 404

    t_date, d_err = parse_date(data["target_date"])
    if d_err:
        return jsonify({"error": d_err}), 400

    base_cost, c_err = parse_positive_float(data["base_total_cost"], "base_total_cost")
    if c_err:
        return jsonify({"error": c_err}), 400

    min_p = max(2, int(data.get("min_participants") or 3))
    max_p = max(min_p, int(data.get("max_participants") or 5))

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO community_pools (
                title, service_id, category, locality, city, latitude, longitude,
                target_date, min_participants, max_participants, current_participants,
                base_total_cost, estimated_shared_cost, status, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1, %s, %s, 'open', %s)
            """,
            (
                str(data["title"]).strip(),
                svc["service_id"],
                svc["category"],
                str(data["locality"]).strip(),
                str(data.get("city") or g.current_user.get("city") or "Bengaluru").strip(),
                float(data.get("latitude") or g.current_user.get("latitude") or 12.9716),
                float(data.get("longitude") or g.current_user.get("longitude") or 77.5946),
                t_date,
                min_p,
                max_p,
                base_cost,
                base_cost,
                g.current_user["user_id"],
            ),
        )
        pool_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO pool_members (pool_id, customer_id, address, notes) VALUES (%s, %s, %s, %s)",
            (
                pool_id,
                g.current_user["user_id"],
                str(data.get("address") or g.current_user.get("address") or data["locality"]).strip(),
                str(data.get("notes") or "Pool organizer").strip(),
            ),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Community pool created.", "pool_id": pool_id}), 201


@pooling_bp.route("/<int:pool_id>/join", methods=["POST"])
@role_required("customer")
def join_community_pool(pool_id):
    data = request.get_json(silent=True) or {}
    address = str(data.get("address") or g.current_user.get("address") or "").strip()
    if not address:
        return jsonify({"error": "Service address is required to join a pool."}), 400
    result, err = join_pool(pool_id, g.current_user["user_id"], address, str(data.get("notes") or "").strip())
    if err:
        return jsonify({"error": err[0]}), err[1]
    return jsonify({"message": "Joined community pool successfully.", **result}), 200


@pooling_bp.route("/<int:pool_id>/leave", methods=["POST"])
@role_required("customer")
def leave_community_pool(pool_id):
    result, err = leave_pool(pool_id, g.current_user["user_id"])
    if err:
        return jsonify({"error": err[0]}), err[1]
    return jsonify({"message": "Left community pool.", **result}), 200


@pooling_bp.route("/<int:pool_id>/finalize", methods=["POST"])
@token_required
def finalize_community_pool(pool_id):
    result, err = finalize_pool(pool_id)
    if err:
        return jsonify({"error": err[0]}), err[1]
    return jsonify({"message": "Community pool finalized!", **result}), 200
