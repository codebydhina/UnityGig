from database import query_one, query_all, execute_write


def get_worker_by_user_id(user_id):
    return query_one(
        """
        SELECT w.*, u.full_name, u.email, u.phone, u.address, u.city, u.latitude, u.longitude
        FROM workers w
        JOIN users u ON w.user_id = u.user_id
        WHERE w.user_id = %s
        """,
        (user_id,),
    )


def get_worker_by_id(worker_id):
    return query_one(
        """
        SELECT w.*, u.full_name, u.email, u.phone, u.city, u.latitude, u.longitude
        FROM workers w
        JOIN users u ON w.user_id = u.user_id
        WHERE w.worker_id = %s
        """,
        (worker_id,),
    )


def get_worker_skills(worker_id):
    return query_all(
        "SELECT skill_id, skill_name, proficiency_level, years_experience FROM worker_skills WHERE worker_id = %s",
        (worker_id,),
    )
