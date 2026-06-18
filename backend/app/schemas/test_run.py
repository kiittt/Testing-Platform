from datetime import datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class RunTriggerType(str, Enum):
    manual = "manual"
    schedule = "schedule"
    ci = "ci"


class RunStatus(str, Enum):
    pending = "pending"
    running = "running"
    passed = "passed"
    failed = "failed"
    canceled = "canceled"


class RunCaseStatus(str, Enum):
    pending = "pending"
    running = "running"
    passed = "passed"
    failed = "failed"
    skipped = "skipped"


class RunStepStatus(str, Enum):
    passed = "passed"
    failed = "failed"
    skipped = "skipped"


class RunLogLevel(str, Enum):
    info = "info"
    warning = "warning"
    error = "error"


class TestRunCreate(BaseModel):
    suite_id: UUID
    environment_id: UUID
    trigger_type: RunTriggerType = RunTriggerType.manual


class TestRunRead(BaseModel):
    id: UUID
    run_no: str
    project_id: UUID
    suite_id: UUID
    environment_id: UUID
    trigger_type: RunTriggerType
    status: RunStatus
    total_count: int
    passed_count: int
    failed_count: int
    skipped_count: int
    duration_ms: int
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    created_by: Optional[UUID]
    created_at: datetime

    model_config = {"from_attributes": True}


class TestRunCaseRead(BaseModel):
    id: UUID
    run_id: UUID
    case_id: UUID
    case_name: str
    status: RunCaseStatus
    error_message: Optional[str]
    duration_ms: int
    started_at: Optional[datetime]
    finished_at: Optional[datetime]

    model_config = {"from_attributes": True}


class TestRunStepRead(BaseModel):
    id: UUID
    run_case_id: UUID
    step_id: UUID
    step_name: str
    status: RunStepStatus
    request_snapshot: dict[str, Any]
    response_snapshot: dict[str, Any]
    error_message: Optional[str]
    duration_ms: int
    created_at: datetime

    model_config = {"from_attributes": True}


class TestRunDetailRead(TestRunRead):
    cases: list[TestRunCaseRead] = Field(default_factory=list)


class TestRunLogCreate(BaseModel):
    level: RunLogLevel = RunLogLevel.info
    message: str = Field(min_length=1)
    context: dict[str, Any] = Field(default_factory=dict)


class TestRunLogRead(BaseModel):
    id: UUID
    run_id: UUID
    level: RunLogLevel
    message: str
    context: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}
