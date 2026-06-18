from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class EnvironmentStatus(str, Enum):
    active = "active"
    readonly = "readonly"
    disabled = "disabled"


class EnvironmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    code: str = Field(min_length=1, max_length=64)
    base_url: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    status: EnvironmentStatus = EnvironmentStatus.active


class EnvironmentUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=64)
    code: Optional[str] = Field(default=None, min_length=1, max_length=64)
    base_url: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[EnvironmentStatus] = None


class EnvironmentStatusUpdate(BaseModel):
    status: EnvironmentStatus


class EnvironmentRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    code: str
    base_url: str
    description: Optional[str]
    status: EnvironmentStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EnvironmentVariableCreate(BaseModel):
    key: str = Field(min_length=1, max_length=128)
    value: str = ""
    is_secret: bool = False
    description: Optional[str] = None


class EnvironmentVariableUpdate(BaseModel):
    key: Optional[str] = Field(default=None, min_length=1, max_length=128)
    value: Optional[str] = None
    is_secret: Optional[bool] = None
    description: Optional[str] = None


class EnvironmentVariableRead(BaseModel):
    id: UUID
    environment_id: UUID
    key: str
    value: str
    is_secret: bool
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
