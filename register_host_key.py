
import paramiko
import hashlib
import base64
from pathlib import Path

HOST = "212.16.86.75"
PORT = 22

EXPECTED_FINGERPRINT = (
    "SHA256:TqTmJGR5NHCSTpOJVWCvc02Z2gUdLODTjxCP7Qw74aM"
)


def get_fingerprint(key):
    digest = hashlib.sha256(key.asbytes()).digest()
    encoded = base64.b64encode(digest).decode().rstrip("=")
    return f"SHA256:{encoded}"


transport = paramiko.Transport((HOST, PORT))

try:
    transport.start_client(timeout=10)

    server_key = transport.get_remote_server_key()
    fingerprint = get_fingerprint(server_key)

    print("Key type:", server_key.get_name())
    print("Received fingerprint:", fingerprint)

    if fingerprint != EXPECTED_FINGERPRINT:
        raise ValueError(
            "Host key fingerprint mismatch! Registration aborted."
        )

    ssh_directory = Path.home() / ".ssh"
    ssh_directory.mkdir(exist_ok=True)

    known_hosts = ssh_directory / "known_hosts"

    host_keys = paramiko.HostKeys()

    if known_hosts.exists():
        host_keys.load(str(known_hosts))

    host_keys.add(
        HOST,
        server_key.get_name(),
        server_key
    )

    host_keys.save(str(known_hosts))

    print("\nHost key verified and saved successfully!")
    print("Known hosts:", known_hosts)

finally:
    transport.close()
