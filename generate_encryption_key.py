
from cryptography.fernet import Fernet
from pathlib import Path

env_path = Path(__file__).resolve().parent / ".env"

if not env_path.exists():
    raise FileNotFoundError(".env file not found!")

env_content = env_path.read_text(encoding="utf-8")

if any(line.startswith("ENCRYPTION_KEY=") for line in env_content.splitlines()):
    print("Encryption key already exists. No changes made.")

else:
    key = Fernet.generate_key().decode()

    with env_path.open("a", encoding="utf-8") as file:
        if env_content and not env_content.endswith("\n"):
            file.write("\n")

        file.write(f"ENCRYPTION_KEY={key}\n")

    print("Encryption key generated and saved to .env")
