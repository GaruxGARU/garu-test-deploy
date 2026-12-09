"""Standard-library HMAC token + PBKDF2 for a teaching lab, not an enterprise identity provider."""
import base64
import hashlib
import hmac
import json
import secrets
import time


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"pbkdf2_sha256$310000${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        method, rounds, salt, digest = encoded.split("$")
        if method != "pbkdf2_sha256":
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(rounds))
        return hmac.compare_digest(actual, bytes.fromhex(digest))
    except (ValueError, TypeError):
        return False


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def issue_token(user_id: int, secret: str) -> str:
    payload = {"sub": user_id, "exp": int(time.time()) + 8 * 3600}
    body = _b64(json.dumps(payload, separators=(",", ":")).encode())
    signature = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
    return body + "." + signature


def verify_token(token: str, secret: str) -> int | None:
    try:
        body, provided = token.split(".", 1)
        actual = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(provided, actual):
            return None
        obj = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        if int(obj["exp"]) <= int(time.time()):
            return None
        user_id = int(obj["sub"])
        return user_id if user_id > 0 else None
    except (ValueError, KeyError, TypeError, UnicodeError):
        return None
