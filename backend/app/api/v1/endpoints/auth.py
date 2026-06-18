from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.exceptions import AppException
from app.core.response import ApiResponse, success
from app.core.security import create_access_token
from app.schemas.auth import AuthUser, LoginRequest, LoginResponse
from app.services.auth import authenticate_user

router = APIRouter(prefix="/auth")


@router.post("/login", response_model=ApiResponse[LoginResponse])
async def login(payload: LoginRequest) -> ApiResponse[LoginResponse]:
    user = authenticate_user(payload.username, payload.password)
    if user is None:
        raise AppException("invalid username or password", code=40110, status_code=401)

    token = create_access_token(subject=user.username)
    return success(
        LoginResponse(
            access_token=token,
            expires_in=settings.access_token_expire_minutes * 60,
            user=user,
        ),
    )


@router.get("/me", response_model=ApiResponse[AuthUser])
async def me(
    current_user: Annotated[AuthUser, Depends(get_current_user)],
) -> ApiResponse[AuthUser]:
    return success(current_user)
