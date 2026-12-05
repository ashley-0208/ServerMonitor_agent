
from cryptography.fernet import Fernet, InvalidToken
from config import ENCRYPTION_KEY


def get_cipher():
    if not ENCRYPTION_KEY:
        raise ValueError("ENCRYPTION_KEY is missing from .env")

    return Fernet(ENCRYPTION_KEY.encode())


def encrypt_password(password):
    if not password:
        raise ValueError("Password cannot be empty")

    cipher = get_cipher()
    encrypted = cipher.encrypt(password.encode())

    return encrypted.decode()


def decrypt_password(encrypted_password):
    cipher = get_cipher()

    try:
        decrypted = cipher.decrypt(encrypted_password.encode())
        return decrypted.decode()

    except InvalidToken:
        raise ValueError("Password decryption failed. Check encryption key.")
