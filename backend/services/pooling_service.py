from database import get_db_connection
from services.notification_service import create_notification


def join_pool(pool_id, customer_id, address, notes=""):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM community_pools WHERE pool_id = %s FOR UPDATE", (pool_id,))
        pool = cursor.fetchone()
        if not pool:
            return None, ("Community pool not found.", 404)
        if pool["status"] != "open":
            return None, ("This community pool is no longer open for joining.", 400)
        if pool["current_participants"] >= pool["max_participants"]:
            return None, ("This community pool has reached its maximum participant limit.", 400)

        cursor.execute(
            "SELECT member_id FROM pool_members WHERE pool_id = %s AND customer_id = %s",
            (pool_id, customer_id),
        )
        if cursor.fetchone():
            return None, ("You have already joined this community pool.", 409)

        cursor.execute(
            "INSERT INTO pool_members (pool_id, customer_id, address, notes) VALUES (%s, %s, %s, %s)",
            (pool_id, customer_id, address, notes),
        )

        cursor.execute("SELECT COUNT(*) AS cnt FROM pool_members WHERE pool_id = %s", (pool_id,))
        new_count = cursor.fetchone()["cnt"]
        new_shared_cost = round(float(pool["base_total_cost"]) / max(new_count, 1), 2)

        cursor.execute(
            """
            UPDATE community_pools
            SET current_participants = %s, estimated_shared_cost = %s
            WHERE pool_id = %s
            """,
            (new_count, new_shared_cost, pool_id),
        )
        conn.commit()

        create_notification(
            customer_id,
            "Joined Community Pool",
            f"You joined '{pool['title']}'. Estimated shared cost is now ₹{new_shared_cost:.2f}.",
            "pool",
            pool_id,
        )

        return {
            "pool_id": pool_id,
            "current_participants": new_count,
            "estimated_shared_cost": new_shared_cost,
        }, None
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def leave_pool(pool_id, customer_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM community_pools WHERE pool_id = %s FOR UPDATE", (pool_id,))
        pool = cursor.fetchone()
        if not pool:
            return None, ("Community pool not found.", 404)
        if pool["status"] != "open":
            return None, ("Cannot leave a pool after it has been finalized.", 400)

        cursor.execute(
            "SELECT member_id FROM pool_members WHERE pool_id = %s AND customer_id = %s",
            (pool_id, customer_id),
        )
        member = cursor.fetchone()
        if not member:
            return None, ("You are not a member of this pool.", 404)

        cursor.execute("DELETE FROM pool_members WHERE member_id = %s", (member["member_id"],))
        cursor.execute("SELECT COUNT(*) AS cnt FROM pool_members WHERE pool_id = %s", (pool_id,))
        new_count = cursor.fetchone()["cnt"]
        new_shared_cost = round(float(pool["base_total_cost"]) / max(new_count, 1), 2)

        cursor.execute(
            """
            UPDATE community_pools
            SET current_participants = %s, estimated_shared_cost = %s
            WHERE pool_id = %s
            """,
            (new_count, new_shared_cost, pool_id),
        )
        conn.commit()
        return {
            "pool_id": pool_id,
            "current_participants": new_count,
            "estimated_shared_cost": new_shared_cost,
        }, None
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def finalize_pool(pool_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM community_pools WHERE pool_id = %s FOR UPDATE", (pool_id,))
        pool = cursor.fetchone()
        if not pool:
            return None, ("Community pool not found.", 404)
        if pool["status"] != "open":
            return None, ("Pool is already finalized or closed.", 400)
        if pool["current_participants"] < pool["min_participants"]:
            return None, (
                f"Cannot finalize pool yet. Needs at least {pool['min_participants']} participants (currently {pool['current_participants']}).",
                400,
            )

        cursor.execute("UPDATE community_pools SET status = 'finalized' WHERE pool_id = %s", (pool_id,))
        conn.commit()
        return {"pool_id": pool_id, "status": "finalized"}, None
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
