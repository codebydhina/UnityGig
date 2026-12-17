from database import query_one, query_all, execute_write


def list_services(category=None, search=None, max_price=None, include_inactive=False):
    sql = "SELECT * FROM services WHERE 1=1"
    params = []
    if not include_inactive:
        sql += " AND is_active = TRUE"
    if category:
        sql += " AND category = %s"
        params.append(category)
    if search:
        sql += " AND (title LIKE %s OR description LIKE %s OR category LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if max_price is not None:
        sql += " AND base_price <= %s"
        params.append(max_price)
    sql += " ORDER BY service_id ASC"
    return query_all(sql, tuple(params))


def get_service_by_id(service_id):
    return query_one("SELECT * FROM services WHERE service_id = %s", (service_id,))
