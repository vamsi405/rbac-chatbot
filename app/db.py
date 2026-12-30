from psycopg_pool import ConnectionPool

from app.config import DB_DSN

pool = ConnectionPool(DB_DSN, min_size=1, max_size=5, open=False)


def query_as(user: dict, sql: str, params: tuple) -> list:
    """Run a query with the user's identity set, so row-level security applies.

    set_config(..., true) lasts only for this transaction, so a pooled
    connection never carries one user's identity into the next request.
    """
    with pool.connection() as conn, conn.transaction():
        conn.execute(
            "SELECT set_config('app.user_id', %s, true),"
            "       set_config('app.role', %s, true),"
            "       set_config('app.dept', %s, true)",
            (user["sub"], user["role"], user["dept"]),
        )
        return conn.execute(sql, params).fetchall()
