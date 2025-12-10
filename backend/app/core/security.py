"""Security utilities for hashing and symmetric encryption."""
from __future__ import annotations

import base64
import hashlib
import os
from typing import Any

from cryptography.fernet import Fernet
from passlib.context import CryptContext

from .config import settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_symmetric_key(secret: str | None = None) -> bytes:
    raw = (secret or settings.secret_key).encode("utf-8")
    digest = hashlib.sha256(raw).digest()
    return base64.urlsafe_b64encode(digest)


def get_cipher(secret: str | None = None) -> Fernet:
    return Fernet(create_symmetric_key(secret))


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


def encrypt_blob(data: bytes, secret: str | None = None) -> bytes:
    return get_cipher(secret).encrypt(data)


def decrypt_blob(data: bytes, secret: str | None = None) -> bytes:
    return get_cipher(secret).decrypt(data)


def encrypt_string(value: str, secret: str | None = None) -> str:
    return encrypt_blob(value.encode("utf-8"), secret).decode("utf-8")


def decrypt_string(value: str, secret: str | None = None) -> str:
    return decrypt_blob(value.encode("utf-8"), secret).decode("utf-8")


def generate_token(length: int = 32) -> str:
    return base64.urlsafe_b64encode(os.urandom(length)).decode("utf-8").rstrip("=")
