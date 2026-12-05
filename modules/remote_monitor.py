
import paramiko


def connect_ssh(host, username, password, port=22):
    client = paramiko.SSHClient()

    # Use only previously trusted SSH host keys
    client.load_system_host_keys()
    client.set_missing_host_key_policy(paramiko.RejectPolicy())

    try:
        client.connect(
            hostname=host,
            port=port,
            username=username,
            password=password,
            timeout=10,
            banner_timeout=10,
            auth_timeout=10,
            look_for_keys=False,
            allow_agent=False
        )

        return client

    except Exception:
        client.close()
        raise


def execute_command(client, command):
    stdin, stdout, stderr = client.exec_command(
        command,
        timeout=15
    )

    output = stdout.read().decode("utf-8", errors="replace")
    error = stderr.read().decode("utf-8", errors="replace")
    exit_code = stdout.channel.recv_exit_status()

    if exit_code != 0:
        raise RuntimeError(error.strip() or f"Command failed: {exit_code}")

    return output.strip()


def get_remote_system_info(client):
    commands = {
        "hostname": "hostname",
        "uptime": "uptime -p",
        "cpu": "top -bn1 | grep 'Cpu(s)'",
        "memory": "free -h",
        "disk": "df -h /",
    }

    result = {}

    for key, command in commands.items():
        result[key] = execute_command(client, command)

    return result
