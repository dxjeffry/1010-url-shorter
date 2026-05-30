import secrets
import string

from app.core.config import settings

ALPHABET = string.ascii_letters + string.digits


def generate_short_code(length: int | None = None) -> str:
    size = length or settings.short_code_length
    return "".join(secrets.choice(ALPHABET) for _ in range(size))
