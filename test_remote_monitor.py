
from getpass import getpass

from modules.remote_monitor import (
    connect_ssh,
    get_remote_system_info
)

HOST = "212.16.86.75"
USERNAME = input("SSH Username: ")
PASSWORD = getpass("SSH Password: ")

client = None

try:
    print("\nConnecting to VPS...")

    client = connect_ssh(
        host=HOST,
        username=USERNAME,
        password=PASSWORD,
        port=22
    )

    print("SSH connection successful!")

    print("\nFetching system information...")

    info = get_remote_system_info(client)

    for key, value in info.items():
        print(f"\n--- {key.upper()} ---")
        print(value)

except Exception as error:
    print("\nConnection failed:")
    print(type(error).__name__, error)

finally:
    if client:
        client.close()
        print("\nSSH connection closed.")
