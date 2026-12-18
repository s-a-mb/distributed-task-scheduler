from cryptography.fernet import Fernet

from app.config import settings


def get_fernet() -> Fernet:
    if not settings.token_encryption_key:
        raise RuntimeError("Token encryption key is not configured")

    return Fernet(settings.token_encryption_key.encode())


def encrypt_token(tkn: str) -> str:
    encrypted = get_fernet().encrypt(tkn.encode())
    return encrypted.decode()


def decrypt_token(encrypted_tkn: str) -> str:
    decrypted = get_fernet().decrypt(encrypted_tkn.encode())
    return decrypted.decode()