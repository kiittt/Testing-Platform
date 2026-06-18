from typing import Annotated, Optional

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import AppException
from app.core.security import decode_access_token
from app.schemas.auth import AuthUser
from app.services.auth import get_auth_user

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[
        Optional[HTTPAuthorizationCredentials],
        Depends(bearer_scheme),
    ],
) -> AuthUser:
    if credentials is None:
        raise AppException("not authenticated", code=40100, status_code=401)

    try:
        username = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise AppException("invalid token", code=40101, status_code=401) from exc

    user = get_auth_user(username)
    if user is None:
        raise AppException("user not found", code=40102, status_code=401)
    return user
