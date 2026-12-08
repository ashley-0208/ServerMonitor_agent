
import sqlite3

from config import DATABASE_PATH
from core.encryption import encrypt_password, decrypt_password


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS servers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                host TEXT NOT NULL,
                port INTEGER DEFAULT 22,
                username TEXT NOT NULL,
                auth_type TEXT DEFAULT 'password',
                ssh_key_path TEXT,
                encrypted_password TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Migration for existing databases
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(servers)"
            ).fetchall()
        ]

        if "encrypted_password" not in columns:
            connection.execute("""
                ALTER TABLE servers
                ADD COLUMN encrypted_password TEXT
            """)


def add_server(
    name,
    host,
    username,
    port=22,
    password=None,
    auth_type="password",
    ssh_key_path=None
):
    encrypted_password = (
        encrypt_password(password) if password else None
    )

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO servers
            (name, host, username, port, auth_type,
             ssh_key_path, encrypted_password)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            host,
            username,
            port,
            auth_type,
            ssh_key_path,
            encrypted_password
        ))

        return cursor.lastrowid


def get_all_servers():
    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT id, name, host, port, username,
                   auth_type, created_at
            FROM servers
            ORDER BY id
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_server(server_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT id, name, host, port, username,
                   auth_type, ssh_key_path, created_at
            FROM servers
            WHERE id = ?
        """, (server_id,))

        row = cursor.fetchone()
        return dict(row) if row else None


def get_server_password(server_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT encrypted_password
            FROM servers
            WHERE id = ?
        """, (server_id,))

        row = cursor.fetchone()

        if not row or not row["encrypted_password"]:
            return None

        return decrypt_password(row["encrypted_password"])


def delete_server(server_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            DELETE FROM servers WHERE id = ?
        """, (server_id,))

        return cursor.rowcount > 0


def update_server(
    server_id,
    name,
    host,
    username,
    port=22,
    password=None
):
    with get_connection() as connection:
        if password:
            encrypted_password = encrypt_password(password)

            cursor = connection.execute("""
                UPDATE servers
                SET name = ?,
                    host = ?,
                    username = ?,
                    port = ?,
                    encrypted_password = ?
                WHERE id = ?
            """, (
                name,
                host,
                username,
                port,
                encrypted_password,
                server_id
            ))
        else:
            cursor = connection.execute("""
                UPDATE servers
                SET name = ?,
                    host = ?,
                    username = ?,
                    port = ?
                WHERE id = ?
            """, (
                name,
                host,
                username,
                port,
                server_id
            ))

        return cursor.rowcount > 0
