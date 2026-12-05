
from core.database import get_server, get_server_password
from modules.remote_monitor import connect_ssh, execute_command

SERVER_ID = 3


def main():
    server = get_server(SERVER_ID)

    if not server:
        print("Server not found!")
        return

    password = get_server_password(SERVER_ID)

    if not password:
        print("Server password not found!")
        return

    print(f"Connecting to {server['name']}...")

    client = None

    try:
        client = connect_ssh(
            host=server["host"],
            username=server["username"],
            password=password,
            port=server["port"],
        )

        print("SSH connection successful!")

        hostname = execute_command(client, "hostname")
        print(f"Hostname: {hostname}")

    except Exception as error:
        print(f"Connection failed: {type(error).__name__}: {error}")

    finally:
        if client:
            client.close()


if __name__ == "__main__":
    main()
