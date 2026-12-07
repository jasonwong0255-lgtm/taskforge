import hashlib
from typing import Annotated

from fastapi import Header, HTTPException, status

from .config import settings


def password_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


DEMO_PASSWORD_HASH = password_hash(settings.demo_password)


def verify_demo_password(value: str) -> bool:
    return password_hash(value) == DEMO_PASSWORD_HASH


def require_auth(authorization: Annotated[str | None, Header()] = None) -> dict[str, str | int]:
    expected = f"Bearer {settings.demo_token}"
    if authorization != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid demo token required. Log in with the demo credentials first.",
        )
    return {"id": 1, "email": settings.demo_email, "name": "Alex Morgan"}
