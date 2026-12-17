from database import query_all, query_one


def get_worker_earnings_summary(worker_id):
    totals = query_one(
        """
        SELECT
            COALESCE(SUM(gross_amount), 0) AS total_gross,
            COALESCE(SUM(platform_fee), 0) AS total_fees,
            COALESCE(SUM(net_amount), 0) AS total_net,
            COALESCE(SUM(CASE WHEN earned_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN net_amount ELSE 0 END), 0) AS weekly_net,
            COALESCE(SUM(CASE WHEN earned_at >= DATE_SUB(NOW(), INTERVAL 30 DAY) THEN net_amount ELSE 0 END), 0) AS monthly_net,
            COUNT(*) AS paid_jobs
        FROM worker_earnings
        WHERE worker_id = %s
        """,
        (worker_id,),
    )
    history = query_all(
        """
        SELECT we.*, s.title AS service_title, p.transaction_ref, p.payment_method, p.commission_rate
        FROM worker_earnings we
        JOIN bookings b ON we.booking_id = b.booking_id
        JOIN services s ON b.service_id = s.service_id
        JOIN payments p ON we.payment_id = p.payment_id
        WHERE we.worker_id = %s
        ORDER BY we.earned_at DESC
        """,
        (worker_id,),
    )
    return totals, history
