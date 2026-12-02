"""Authentication helpers using the Python standard library.

New passwords use PBKDF2-HMAC-SHA256. Legacy bcrypt hashes created by older
BillWise versions remain verifiable when the bcrypt package is installed.
JWTs remain HS256-compatible with the previous python-jose implementation.
"""
import os
import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import User

SECRET_KEY = os.getenv("JWT_SECRET", "local-development-secret-change-before-deploy")
if os.getenv("ENVIRONMENT", "development").lower() == "production" and SECRET_KEY == "local-development-secret-change-before-deploy":
    raise RuntimeError("JWT_SECRET must be configured with a strong secret in production")
ALGORITHM = "HS256"
PBKDF2_ITERATIONS = 310_000
bearer_scheme = HTTPBearer(auto_error=False)


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${_b64encode(salt)}${_b64encode(digest)}"


def verify_password(password: str, hashed: str) -> bool:
    try:
        if hashed.startswith("pbkdf2_sha256$"):
            _, iterations, salt, expected = hashed.split("$", 3)
            actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), _b64decode(salt), int(iterations))
            return hmac.compare_digest(actual, _b64decode(expected))
        if hashed.startswith(("$2a$", "$2b$", "$2y$")):
            try:
                import bcrypt
                return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
            except ImportError:
                return False
    except (ValueError, TypeError, UnicodeError):
        return False
    return False


def create_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    header = {"alg": ALGORITHM, "typ": "JWT"}
    payload = {"sub": str(user_id), "iat": int(now.timestamp()), "exp": int((now + timedelta(days=7)).timestamp())}
    signing_input = f"{_b64encode(json.dumps(header, separators=(',', ':')).encode())}.{_b64encode(json.dumps(payload, separators=(',', ':')).encode())}"
    signature = hmac.new(SECRET_KEY.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256).digest()
    return f"{signing_input}.{_b64encode(signature)}"


def _decode_token(token: str) -> dict:
    header_part, payload_part, signature_part = token.split(".")
    signing_input = f"{header_part}.{payload_part}"
    expected = hmac.new(SECRET_KEY.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, _b64decode(signature_part)):
        raise ValueError("Invalid token signature")
    header = json.loads(_b64decode(header_part))
    payload = json.loads(_b64decode(payload_part))
    if header.get("alg") != ALGORITHM:
        raise ValueError("Unsupported token algorithm")
    if int(payload.get("exp", 0)) <= int(datetime.now(timezone.utc).timestamp()):
        raise ValueError("Expired token")
    return payload


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)):
    error = HTTPException(status_code=401, detail="Invalid or expired session", headers={"WWW-Authenticate": "Bearer"})
    try:
        if not credentials or not credentials.credentials:
            raise error
        payload = _decode_token(credentials.credentials)
        user_id = int(payload.get("sub"))
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        raise error
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise error
    return user
