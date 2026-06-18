from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.test_case import TestCaseRead


class SuiteType(str, Enum):
    smoke = "smoke"
    regression = "regression"
    custom = "custom"


class SuitePriority(str, Enum):
    p0 = "P0"
    p1 = "P1"
    p2 = "P2"


class SuiteStatus(str, Enum):
    active = "active"
    disabled = "disabled"


class TestSuiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    suite_type: SuiteType = SuiteType.custom
    priority: SuitePriority = SuitePriority.p1
    owner_id: Optional[UUID] = None
    schedule_enabled: bool = False
    cron_expr: Optional[str] = Field(default=None, max_length=64)
    status: SuiteStatus = SuiteStatus.active


class TestSuiteUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    suite_type: Optional[SuiteType] = None
    priority: Optional[SuitePriority] = None
    owner_id: Optional[UUID] = None
    schedule_enabled: Optional[bool] = None
    cron_expr: Optional[str] = Field(default=None, max_length=64)
    status: Optional[SuiteStatus] = None


class TestSuiteStatusUpdate(BaseModel):
    status: SuiteStatus


class TestSuiteRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    suite_type: SuiteType
    priority: SuitePriority
    owner_id: Optional[UUID]
    schedule_enabled: bool
    cron_expr: Optional[str]
    status: SuiteStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestSuiteCaseCreate(BaseModel):
    case_id: UUID
    run_order: int = Field(default=1, ge=1)
    enabled: bool = True


class TestSuiteCaseUpdate(BaseModel):
    run_order: Optional[int] = Field(default=None, ge=1)
    enabled: Optional[bool] = None


class TestSuiteCaseRead(BaseModel):
    id: UUID
    suite_id: UUID
    case_id: UUID
    run_order: int
    enabled: bool
    created_at: datetime
    updated_at: datetime
    case: Optional[TestCaseRead] = None

    model_config = {"from_attributes": True}
