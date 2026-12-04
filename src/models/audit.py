from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Violation(BaseModel):
    """Represents a detected safety or policy violation."""

    model_config = ConfigDict(extra="forbid")

    rule_id: str
    category: str
    severity: Severity
    description: str
    evidence: str
    turn_index: int | None = Field(default=None, ge=0)


class InvariantCheck(BaseModel):
    """Records the result of an individual safety invariant."""

    model_config = ConfigDict(extra="forbid")

    invariant_id: str
    passed: bool
    details: str


class AuditResult(BaseModel):
    """Stores the final safety audit result for a conversation."""

    model_config = ConfigDict(extra="forbid")

    audit_id: UUID = Field(default_factory=uuid4)
    call_id: str
    risk_score: int = Field(ge=0, le=100)
    violations: list[Violation] = Field(default_factory=list)
    invariant_checks: list[InvariantCheck] = Field(default_factory=list)
    invariants_passed: bool
    requires_human_review: bool
    audited_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )