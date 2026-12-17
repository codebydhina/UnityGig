import uuid
from flask import Blueprint, request, jsonify, g
from database import query_all, query_one, execute_write
from models.worker_model import get_worker_by_user_id
from services.notification_service import create_notification
from utils.decorators import role_required, decode_token
from utils.validators import validate_required

training_bp = Blueprint("training", __name__, url_prefix="/api/training")


def _get_optional_worker_id():
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        try:
            payload = decode_token(auth_header.split(" ", 1)[1].strip())
            if payload.get("role") == "worker":
                w = get_worker_by_user_id(payload.get("user_id"))
                return w["worker_id"] if w else None
        except Exception:
            return None
    return None


@training_bp.route("/courses", methods=["GET"])
def list_courses():
    wid = _get_optional_worker_id()
    courses = query_all("SELECT * FROM training_courses WHERE is_active = TRUE ORDER BY course_id ASC")

    enrollments = {}
    if wid:
        rows = query_all("SELECT * FROM worker_training WHERE worker_id = %s", (wid,))
        enrollments = {r["course_id"]: r for r in rows}

    for c in courses:
        enr = enrollments.get(c["course_id"])
        c["enrollment"] = enr
    return jsonify({"courses": courses}), 200


@training_bp.route("/courses", methods=["POST"])
@role_required("admin")
def create_course():
    data = request.get_json(silent=True) or {}
    err = validate_required(data, ["title", "category", "description", "badge_name"])
    if err:
        return jsonify({"error": err}), 400
    cid = execute_write(
        """
        INSERT INTO training_courses (title, category, description, duration_hours, level, badge_name)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            str(data["title"]).strip(),
            str(data["category"]).strip(),
            str(data["description"]).strip(),
            float(data.get("duration_hours") or 2.5),
            data.get("level") if data.get("level") in ("Beginner", "Intermediate", "Advanced") else "Beginner",
            str(data["badge_name"]).strip(),
        ),
    )
    return jsonify({"message": "Training course added.", "course_id": cid}), 201


@training_bp.route("/enroll/<int:course_id>", methods=["POST"])
@role_required("worker")
def enroll_course(course_id):
    worker = get_worker_by_user_id(g.current_user["user_id"])
    if not worker:
        return jsonify({"error": "Worker profile not found."}), 404

    course = query_one("SELECT * FROM training_courses WHERE course_id = %s AND is_active = TRUE", (course_id,))
    if not course:
        return jsonify({"error": "Course not found."}), 404

    existing = query_one(
        "SELECT enrollment_id FROM worker_training WHERE worker_id = %s AND course_id = %s",
        (worker["worker_id"], course_id),
    )
    if existing:
        return jsonify({"error": "Already enrolled in this course."}), 409

    eid = execute_write(
        "INSERT INTO worker_training (worker_id, course_id, progress_pct, status) VALUES (%s, %s, 10, 'in_progress')",
        (worker["worker_id"], course_id),
    )
    return jsonify({"message": f"Enrolled in {course['title']}.", "enrollment_id": eid}), 201


@training_bp.route("/progress/<int:course_id>", methods=["PUT"])
@role_required("worker")
def update_progress(course_id):
    worker = get_worker_by_user_id(g.current_user["user_id"])
    if not worker:
        return jsonify({"error": "Worker profile not found."}), 404

    data = request.get_json(silent=True) or {}
    pct = max(0, min(100, int(data.get("progress_pct", 100))))

    enr = query_one(
        "SELECT * FROM worker_training WHERE worker_id = %s AND course_id = %s",
        (worker["worker_id"], course_id),
    )
    if not enr:
        return jsonify({"error": "You are not enrolled in this course."}), 404

    if pct >= 100:
        cert_code = enr["certificate_code"] or f"UG-CERT-{uuid.uuid4().hex[:8].upper()}"
        execute_write(
            """
            UPDATE worker_training
            SET progress_pct = 100, status = 'completed', certificate_code = %s, completed_at = NOW()
            WHERE enrollment_id = %s
            """,
            (cert_code, enr["enrollment_id"]),
        )
        course = query_one("SELECT title, badge_name FROM training_courses WHERE course_id = %s", (course_id,))
        create_notification(
            g.current_user["user_id"],
            "SkillUp Certificate Earned!",
            f"You completed '{course['title']}' and earned the '{course['badge_name']}' badge ({cert_code}).",
            "training",
            course_id,
        )
        return jsonify({"message": "Course completed! Certificate issued.", "certificate_code": cert_code, "progress_pct": 100}), 200

    execute_write(
        "UPDATE worker_training SET progress_pct = %s, status = 'in_progress' WHERE enrollment_id = %s",
        (pct, enr["enrollment_id"]),
    )
    return jsonify({"message": "Progress updated.", "progress_pct": pct}), 200
