
from getpass import getpass

from core.database import (
    init_db,
    add_server,
    get_server_password,
    delete_server,
    get_connection
)

init_db()

password = getpass("Enter a test password: ")

# Add test server
server_id = add_server(
    name="Encryption Test VPS",
    host="192.168.1.100",
    username="ubuntu",
    port=22,
    password=password
)

print("\nServer added. ID:", server_id)

# Read encrypted password directly from database
with get_connection() as connection:
    row = connection.execute(
        "SELECT encrypted_password FROM servers WHERE id = ?",
        (server_id,)
    ).fetchone()

    encrypted_password = row["encrypted_password"]

print("\nEncrypted password in database:")
print(encrypted_password)

# Decrypt password through database function
decrypted_password = get_server_password(server_id)

print("\nEncryption check:", encrypted_password != password)
print("Decryption check:", decrypted_password == password)

# Cleanup test server
print("\nTest server deleted:", delete_server(server_id))
