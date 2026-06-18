from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "ok"
    data: Optional[T] = None


def success(data: Any = None, message: str = "ok") -> ApiResponse[Any]:
    return ApiResponse(code=0, message=message, data=data)
