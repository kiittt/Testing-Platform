from datetime import datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class MockMethod(str, Enum):
    get = "GET"
    post = "POST"
    put = "PUT"
    patch = "PATCH"
    delete = "DELETE"


class MockEndpointStatus(str, Enum):
    active = "active"
    disabled = "disabled"


class MockRuleMatchType(str, Enum):
    exact = "exact"
    contains = "contains"
    regex = "regex"
    json_path = "json_path"


class MockEndpointCreate(BaseModel):
    environment_id: UUID
    name: str = Field(min_length=1, max_length=255)
    method: MockMethod
    path: str = Field(min_length=1, max_length=255)
    status: MockEndpointStatus = MockEndpointStatus.active
    created_by: Optional[UUID] = None


class MockEndpointUpdate(BaseModel):
    environment_id: Optional[UUID] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    method: Optional[MockMethod] = None
    path: Optional[str] = Field(default=None, min_length=1, max_length=255)
    status: Optional[MockEndpointStatus] = None
    created_by: Optional[UUID] = None


class MockEndpointStatusUpdate(BaseModel):
    status: MockEndpointStatus


class MockEndpointRead(BaseModel):
    id: UUID
    project_id: UUID
    environment_id: UUID
    name: str
    method: MockMethod
    path: str
    status: MockEndpointStatus
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MockRuleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    priority: int = Field(default=1, ge=1)
    match_type: MockRuleMatchType = MockRuleMatchType.exact
    match_config: dict[str, Any] = Field(default_factory=dict)
    response_status: int = Field(default=200, ge=100, le=599)
    response_headers: dict[str, Any] = Field(default_factory=dict)
    response_body: Any = Field(default_factory=dict)
    delay_ms: int = Field(default=0, ge=0, le=60000)
    enabled: bool = True


class MockRuleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    priority: Optional[int] = Field(default=None, ge=1)
    match_type: Optional[MockRuleMatchType] = None
    match_config: Optional[dict[str, Any]] = None
    response_status: Optional[int] = Field(default=None, ge=100, le=599)
    response_headers: Optional[dict[str, Any]] = None
    response_body: Any = None
    delay_ms: Optional[int] = Field(default=None, ge=0, le=60000)
    enabled: Optional[bool] = None


class MockRuleRead(BaseModel):
    id: UUID
    endpoint_id: UUID
    name: str
    priority: int
    match_type: MockRuleMatchType
    match_config: dict[str, Any]
    response_status: int
    response_headers: dict[str, Any]
    response_body: Any
    delay_ms: int
    enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
