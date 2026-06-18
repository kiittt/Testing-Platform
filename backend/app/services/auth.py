from functools import lru_cache
from typing import Optional

from app.core.config import settings
from app.core.security import get_password_hash, verify_password
from app.schemas.auth import AuthUser


@lru_cache
def _dev_admin_password_hash() -> str:
    return get_password_hash(settings.dev_admin_password)


def get_auth_user(username: str) -> Optional[AuthUser]:
    if username != settings.dev_admin_username:
        return None
    return AuthUser(
        username=settings.dev_admin_username,
        display_name=settings.dev_admin_display_name,
        email=settings.dev_admin_email,
        roles=["admin"],
        permissions=["*"],
    )


def authenticate_user(username: str, password: str) -> Optional[AuthUser]:
    user = get_auth_user(username)
    if user is None:
        return None
    if not verify_password(password, _dev_admin_password_hash()):
        return None
    return user
