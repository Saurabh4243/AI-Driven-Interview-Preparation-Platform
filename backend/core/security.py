"""
Security utilities: password hashing, JWT tokens.
"""

import os
import jwt
import hashlib
from datetime import datetime, timedelta
from django.contrib.auth.hashers import make_password, check_password


def hash_password(password: str) -> str:
    """Hash a password using Django's configured hasher."""
    return make_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return check_password(plain_password, hashed_password)


def _get_jwt_secret() -> str:
    """
    Build a strong deterministic secret for HS256, even if SECRET_KEY is short.
    """
    raw_secret = os.getenv("SECRET_KEY", "django-insecure-dev-key")
    return hashlib.sha256(raw_secret.encode("utf-8")).hexdigest()


def create_access_token(user_id: str, email: str) -> str:
    """Create JWT access token for user."""
    secret = _get_jwt_secret()
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def create_refresh_token(user_id: str) -> str:
    """Create JWT refresh token."""
    secret = _get_jwt_secret()
    payload = {
        "user_id": user_id,
        "type": "refresh",
        "exp": datetime.utcnow() + timedelta(days=7),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_token(token: str) -> dict | None:
    """Decode and validate JWT token. Returns payload or None."""
    try:
        # Compatibility: earlier versions signed using raw SECRET_KEY directly.
        # Try both secrets so existing tokens don't instantly break.
        secrets = [
            _get_jwt_secret(),
            os.getenv("SECRET_KEY", "django-insecure-dev-key"),
        ]
        # Deduplicate while preserving order
        deduped: list[str] = []
        for s in secrets:
            if s not in deduped:
                deduped.append(s)

        for secret in deduped:
            try:
                return jwt.decode(token, secret, algorithms=["HS256"])
            except jwt.InvalidTokenError:
                continue
        return None
    except jwt.ExpiredSignatureError:
        return None
