
from getpass import getpass

from core.encryption import (
    encrypt_password,
    decrypt_password
)

password = getpass("Enter a test password: ")

encrypted = encrypt_password(password)
decrypted = decrypt_password(encrypted)

print("\nEncryption successful!")
print("Encrypted password:", encrypted)
print("Decryption successful:", decrypted == password)
