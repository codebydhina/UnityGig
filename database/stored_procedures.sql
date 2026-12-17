-- UnityGig Stored Procedures
USE unitygig_db;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_recalculate_worker_rating //
CREATE PROCEDURE sp_recalculate_worker_rating(IN p_worker_id INT)
BEGIN
    UPDATE workers w
    LEFT JOIN (
        SELECT
            worker_id,
            ROUND(AVG(rating), 2) AS avg_rating,
            COUNT(*) AS cnt_reviews
        FROM reviews
        WHERE worker_id = p_worker_id
        GROUP BY worker_id
    ) r ON w.worker_id = r.worker_id
    SET
        w.rating_avg = COALESCE(r.avg_rating, 0.00),
        w.total_reviews = COALESCE(r.cnt_reviews, 0)
    WHERE w.worker_id = p_worker_id;
END //

DROP PROCEDURE IF EXISTS sp_refresh_pool_cost //
CREATE PROCEDURE sp_refresh_pool_cost(IN p_pool_id INT)
BEGIN
    DECLARE v_count INT DEFAULT 1;
    DECLARE v_base DECIMAL(10, 2) DEFAULT 0.00;

    SELECT COUNT(*) INTO v_count FROM pool_members WHERE pool_id = p_pool_id;
    SELECT base_total_cost INTO v_base FROM community_pools WHERE pool_id = p_pool_id;

    UPDATE community_pools
    SET
        current_participants = v_count,
        estimated_shared_cost = ROUND(v_base / GREATEST(v_count, 1), 2)
    WHERE pool_id = p_pool_id;
END //

DROP PROCEDURE IF EXISTS sp_get_platform_stats //
CREATE PROCEDURE sp_get_platform_stats()
BEGIN
    SELECT
        (SELECT COUNT(*) FROM users WHERE role = 'customer') AS total_customers,
        (SELECT COUNT(*) FROM workers) AS total_workers,
        (SELECT COUNT(*) FROM workers WHERE verification_status = 'verified') AS verified_workers,
        (SELECT COUNT(*) FROM bookings WHERE status = 'Completed') AS completed_bookings,
        (SELECT COUNT(*) FROM community_pools WHERE status IN ('open', 'finalized', 'in_progress')) AS active_pools,
        (SELECT COALESCE(SUM(worker_net_amount), 0) FROM payments WHERE payment_status = 'completed') AS total_worker_earnings;
END //

DELIMITER ;
