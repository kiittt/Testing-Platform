from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ProjectStatus(str, Enum):
    active = "active"
    archived = "archived"
    disabled = "disabled"


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    code: str = Field(min_length=1, max_length=64)
    description: Optional[str] = None
    owner_id: Optional[UUID] = None
    status: ProjectStatus = ProjectStatus.active


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=128)
    code: Optional[str] = Field(default=None, min_length=1, max_length=64)
    description: Optional[str] = None
    owner_id: Optional[UUID] = None
    status: Optional[ProjectStatus] = None


class ProjectStatusUpdate(BaseModel):
    status: ProjectStatus


class ProjectRead(BaseModel):
    id: UUID
    name: str
    code: str
    description: Optional[str]
    owner_id: Optional[UUID]
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectModuleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    code: str = Field(min_length=1, max_length=64)
    parent_id: Optional[UUID] = None
    sort_order: int = 0


class ProjectModuleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=128)
    code: Optional[str] = Field(default=None, min_length=1, max_length=64)
    parent_id: Optional[UUID] = None
    sort_order: Optional[int] = None


class ProjectModuleRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    code: str
    parent_id: Optional[UUID]
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectMemberCreate(BaseModel):
    user_id: Optional[UUID] = None
    username: Optional[str] = Field(default=None, min_length=1, max_length=64)
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=64)
    email: Optional[str] = Field(default=None, max_length=128)
    role_in_project: str = Field(default="member", min_length=1, max_length=64)


class ProjectMemberUpdate(BaseModel):
    role_in_project: str = Field(min_length=1, max_length=64)


class ProjectMemberRead(BaseModel):
    id: UUID
    project_id: UUID
    user_id: UUID
    username: str
    display_name: str
    email: str
    role_in_project: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
