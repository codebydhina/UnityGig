from database import query_one, query_all, execute_write


def find_user_by_email(email):
    return query_one("SELECT * FROM users WHERE email = %s", (email,))


def find_user_by_id(user_id):
    return query_one(
        """
        SELECT user_id, full_name, email, phone, role, address, city, latitude, longitude, is_active, created_at
        FROM users WHERE user_id = %s
        """,
        (user_id,),
    )


def create_user(full_name, email, phone, password_hash, role, address, city="Bengaluru", lat=12.9716, lon=77.5946):
    return execute_write(
        """
        INSERT INTO users (full_name, email, phone, password_hash, role, address, city, latitude, longitude)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (full_name, email, phone, password_hash, role, address, city, lat, lon),
    )


def update_user_profile(user_id, full_name, phone, address, city):
    execute_write(
        """
        UPDATE users SET full_name = %s, phone = %s, address = %s, city = %s
        WHERE user_id = %s
        """,
        (full_name, phone, address, city, user_id),
    )
    return find_user_by_id(user_id)
