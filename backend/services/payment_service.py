import uuid
from database import get_db_connection, query_one
from services.notification_service import create_notification


def get_commission_rate():
    row = query_one("SELECT setting_value FROM platform_settings WHERE setting_key = 'commission_rate'")
    try:
        return float(row["setting_value"]) if row else 5.00
    except (TypeError, ValueError):
        return 5.00


def calculate_fairpay_split(gross_amount, commission_rate=None):
    rate = float(commission_rate if commission_rate is not None else get_commission_rate())
    gross = round(float(gross_amount), 2)
    platform_fee = round(gross * (rate / 100.0), 2)
    worker_net = round(gross - platform_fee, 2)
    return {
        "gross_amount": gross,
        "commission_rate": rate,
        "platform_fee": platform_fee,
        "worker_net_amount": worker_net,
    }


def process_sandbox_payment(booking_id, customer_id, payment_method="UPI Sandbox"):
    """
    Process a verified sandbox payment for a completed booking.
    Creates records in `payments` and `worker_earnings` atomically.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT b.booking_id, b.customer_id, b.worker_id, b.estimated_amount, b.final_amount, b.status,
                   w.user_id AS worker_user_id, s.title AS service_title
            FROM bookings b
            JOIN workers w ON b.worker_id = w.worker_id
            JOIN services s ON b.service_id = s.service_id
            WHERE b.booking_id = %s
            """,
            (booking_id,),
        )
        booking = cursor.fetchone()
        if not booking:
            return None, ("Booking not found.", 404)
        if booking["customer_id"] != customer_id:
            return None, ("Only the booking customer can pay for this booking.", 403)
        if booking["status"] != "Completed":
            return None, ("Payment can only be processed after the job is Completed.", 400)

        cursor.execute("SELECT payment_id FROM payments WHERE booking_id = %s AND payment_status = 'completed'", (booking_id,))
        if cursor.fetchone():
            return None, ("Payment has already been completed for this booking.", 409)

        amount = float(booking["final_amount"] or booking["estimated_amount"])
        split = calculate_fairpay_split(amount)
        txn_ref = f"UG-TXN-{uuid.uuid4().hex[:10].upper()}"

        cursor.execute(
            """
            INSERT INTO payments (
                booking_id, customer_id, worker_id, amount, platform_fee,
                worker_net_amount, commission_rate, payment_method, transaction_ref,
                payment_status, paid_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'completed', NOW())
            """,
            (
                booking_id,
                customer_id,
                booking["worker_id"],
                split["gross_amount"],
                split["platform_fee"],
                split["worker_net_amount"],
                split["commission_rate"],
                payment_method,
                txn_ref,
            ),
        )
        payment_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO worker_earnings (
                worker_id, payment_id, booking_id, gross_amount, platform_fee, net_amount, payout_status
            ) VALUES (%s, %s, %s, %s, %s, %s, 'paid')
            """,
            (
                booking["worker_id"],
                payment_id,
                booking_id,
                split["gross_amount"],
                split["platform_fee"],
                split["worker_net_amount"],
            ),
        )

        conn.commit()

        create_notification(
            booking["worker_user_id"],
            "FairPay Payout Credited",
            f"₹{split['worker_net_amount']:.2f} net earnings credited for {booking['service_title']} (Platform fee: ₹{split['platform_fee']:.2f}).",
            "payment",
            payment_id,
        )

        return {
            "payment_id": payment_id,
            "booking_id": booking_id,
            "transaction_ref": txn_ref,
            "payment_method": payment_method,
            "payment_status": "completed",
            **split,
        }, None
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
