import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, UTC

from core.config import settings


SECRET_KEY = settings.secret_key.encode()
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    hashed_password = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000,
    ).hex()

    return f"{salt}${hashed_password}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    salt, password_hash = hashed_password.split("$")
    check_hash = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode(),
        salt.encode(),
        100000,
    ).hex()

    return hmac.compare_digest(check_hash, password_hash)


def create_access_token(data: dict) -> str:
    payload = data.copy()
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload["exp"] = int(expire.timestamp())

    payload_bytes = json.dumps(payload).encode()
    payload_encoded = _b64encode(payload_bytes)
    signature = hmac.new(SECRET_KEY, payload_encoded.encode(), hashlib.sha256).digest()

    return f"{payload_encoded}.{_b64encode(signature)}"


def decode_access_token(token: str) -> dict | None:
    try:
        payload_encoded, signature_encoded = token.split(".")
        expected_signature = hmac.new(
            SECRET_KEY,
            payload_encoded.encode(),
            hashlib.sha256,
        ).digest()

        if not hmac.compare_digest(_b64encode(expected_signature), signature_encoded):
            return None

        payload = json.loads(_b64decode(payload_encoded))
        if payload.get("exp", 0) < int(datetime.now(UTC).timestamp()):
            return None

        return payload
    except (ValueError, json.JSONDecodeError):
        return None


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


def _b64decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)
