from datetime import datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class CaseType(str, Enum):
    api = "api"
    ui = "ui"
    mixed = "mixed"


class CasePriority(str, Enum):
    p0 = "P0"
    p1 = "P1"
    p2 = "P2"


class CaseStatus(str, Enum):
    draft = "draft"
    active = "active"
    disabled = "disabled"


class StepType(str, Enum):
    api = "api"
    ui = "ui"
    wait = "wait"
    script = "script"


class VariableSource(str, Enum):
    static = "static"
    env = "env"
    extract = "extract"


class TestCaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    module_id: Optional[UUID] = None
    case_type: CaseType = CaseType.api
    priority: CasePriority = CasePriority.p1
    status: CaseStatus = CaseStatus.draft
    owner_id: Optional[UUID] = None
    tags: list[str] = Field(default_factory=list)
    description: Optional[str] = None


class TestCaseUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    module_id: Optional[UUID] = None
    case_type: Optional[CaseType] = None
    priority: Optional[CasePriority] = None
    status: Optional[CaseStatus] = None
    owner_id: Optional[UUID] = None
    tags: Optional[list[str]] = None
    description: Optional[str] = None


class TestCaseStatusUpdate(BaseModel):
    status: CaseStatus


class TestCaseRead(BaseModel):
    id: UUID
    project_id: UUID
    module_id: Optional[UUID]
    name: str
    case_type: CaseType
    priority: CasePriority
    status: CaseStatus
    owner_id: Optional[UUID]
    tags: list[str]
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestCaseStepCreate(BaseModel):
    step_order: int = Field(default=1, ge=1)
    step_type: StepType = StepType.api
    name: str = Field(min_length=1, max_length=255)
    config: dict[str, Any] = Field(default_factory=dict)
    assertion: dict[str, Any] = Field(default_factory=dict)


class TestCaseStepUpdate(BaseModel):
    step_order: Optional[int] = Field(default=None, ge=1)
    step_type: Optional[StepType] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    config: Optional[dict[str, Any]] = None
    assertion: Optional[dict[str, Any]] = None


class TestCaseStepRead(BaseModel):
    id: UUID
    case_id: UUID
    step_order: int
    step_type: StepType
    name: str
    config: dict[str, Any]
    assertion: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestCaseVariableCreate(BaseModel):
    key: str = Field(min_length=1, max_length=128)
    value: str = ""
    source: VariableSource = VariableSource.static


class TestCaseVariableUpdate(BaseModel):
    key: Optional[str] = Field(default=None, min_length=1, max_length=128)
    value: Optional[str] = None
    source: Optional[VariableSource] = None


class TestCaseVariableRead(BaseModel):
    id: UUID
    case_id: UUID
    key: str
    value: str
    source: VariableSource
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
