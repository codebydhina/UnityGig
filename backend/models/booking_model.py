from database import query_one, query_all


def get_booking_detail(booking_id):
    return query_one(
        """
        SELECT b.*, s.title AS service_title, s.category AS service_category,
               cu.full_name AS customer_name, cu.phone AS customer_phone,
               wu.full_name AS worker_name, wu.phone AS worker_phone, w.user_id AS worker_user_id,
               p.payment_status, p.transaction_ref, p.platform_fee, p.worker_net_amount
        FROM bookings b
        JOIN services s ON b.service_id = s.service_id
        JOIN users cu ON b.customer_id = cu.user_id
        JOIN workers w ON b.worker_id = w.worker_id
        JOIN users wu ON w.user_id = wu.user_id
        LEFT JOIN payments p ON b.booking_id = p.booking_id
        WHERE b.booking_id = %s
        """,
        (booking_id,),
    )
