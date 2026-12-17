from flask import Blueprint, request, jsonify, g
from database import query_all, query_one
from models.worker_model import get_worker_by_user_id
from models.payment_model import get_worker_earnings_summary
from services.payment_service import get_commission_rate, calculate_fairpay_split, process_sandbox_payment
from utils.decorators import token_required, role_required

earnings_bp = Blueprint("earnings", __name__, url_prefix="/api/earnings")


@earnings_bp.route("", methods=["GET"])
@token_required
def get_earnings():
    role = g.current_user["role"]
    commission_rate = get_commission_rate()

    if role == "worker":
        worker = get_worker_by_user_id(g.current_user["user_id"])
        if not worker:
            return jsonify({"error": "Worker profile not found."}), 404
        totals, history = get_worker_earnings_summary(worker["worker_id"])
        return jsonify(
            {
                "commission_rate": commission_rate,
                "summary": totals,
                "history": history,
                "example_breakdown": calculate_fairpay_split(1000, commission_rate),
            }
        ), 200

    if role == "admin":
        totals = query_one(
            """
            SELECT
                COALESCE(SUM(amount), 0) AS total_gross,
                COALESCE(SUM(platform_fee), 0) AS total_fees,
                COALESCE(SUM(worker_net_amount), 0) AS total_net,
                COUNT(*) AS total_transactions
            FROM payments
            WHERE payment_status = 'completed'
            """
        )
        return jsonify(
            {
                "commission_rate": commission_rate,
                "summary": totals,
                "example_breakdown": calculate_fairpay_split(1000, commission_rate),
            }
        ), 200

    # Customer view: FairPay transparency on their own payments
    payments = query_all(
        """
        SELECT p.*, s.title AS service_title, wu.full_name AS worker_name
        FROM payments p
        JOIN bookings b ON p.booking_id = b.booking_id
        JOIN services s ON b.service_id = s.service_id
        JOIN workers w ON p.worker_id = w.worker_id
        JOIN users wu ON w.user_id = wu.user_id
        WHERE p.customer_id = %s
        ORDER BY p.paid_at DESC
        """,
        (g.current_user["user_id"],),
    )
    return jsonify(
        {
            "commission_rate": commission_rate,
            "payments": payments,
            "example_breakdown": calculate_fairpay_split(1000, commission_rate),
        }
    ), 200


@earnings_bp.route("/history", methods=["GET"])
@token_required
def get_earnings_history():
    role = g.current_user["role"]
    if role == "worker":
        worker = get_worker_by_user_id(g.current_user["user_id"])
        _, history = get_worker_earnings_summary(worker["worker_id"])
        return jsonify({"history": history}), 200

    if role == "admin":
        history = query_all(
            """
            SELECT p.*, s.title AS service_title, cu.full_name AS customer_name, wu.full_name AS worker_name
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            JOIN services s ON b.service_id = s.service_id
            JOIN users cu ON p.customer_id = cu.user_id
            JOIN workers w ON p.worker_id = w.worker_id
            JOIN users wu ON w.user_id = wu.user_id
            ORDER BY p.created_at DESC
            """
        )
        return jsonify({"history": history}), 200

    return jsonify({"error": "Use /api/earnings for customer payment history."}), 403


@earnings_bp.route("/pay/<int:booking_id>", methods=["POST"])
@role_required("customer")
def pay_booking(booking_id):
    data = request.get_json(silent=True) or {}
    method = str(data.get("payment_method") or "UPI Sandbox").strip()
    result, err = process_sandbox_payment(booking_id, g.current_user["user_id"], method)
    if err:
        return jsonify({"error": err[0]}), err[1]
    return jsonify({"message": "Payment verified and settled via FairPay.", "payment": result}), 200
