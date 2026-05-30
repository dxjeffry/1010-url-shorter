import hashlib

from app.core.config import settings


def hash_ip(ip: str) -> str:
    return hashlib.sha256(f"{settings.jwt_secret_key}:{ip}".encode()).hexdigest()
