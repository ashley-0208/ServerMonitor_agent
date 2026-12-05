
from core.database import (
    init_db,
    add_server,
    get_all_servers,
    get_server,
    delete_server
)

init_db()

# Add a test server
server_id = add_server(
    name="Test VPS",
    host="192.168.1.100",
    username="ubuntu",
    port=22
)

print("Added server ID:", server_id)

# Get all servers
print("\nAll servers:")
print(get_all_servers())

# Get one server
print("\nSingle server:")
print(get_server(server_id))

# Delete server
print("\nDelete result:")
print(delete_server(server_id))

# Check deletion
print("\nServers after deletion:")
print(get_all_servers())
