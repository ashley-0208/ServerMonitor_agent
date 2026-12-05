from core.database import init_db, get_connection

init_db()

with get_connection() as connection:
    columns = connection.execute(
        "PRAGMA table_info(servers)"
    ).fetchall()

    for column in columns:
        print(column["name"])