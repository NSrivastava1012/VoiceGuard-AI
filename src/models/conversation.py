from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Speaker(str, Enum):
    USER = "user"
    AGENT = "agent"


class ConversationTurn(BaseModel):
    """Represents one message in a voice-agent conversation."""

    model_config = ConfigDict(extra="forbid")

    speaker: Speaker
    text: str = Field(min_length=1)
    timestamp: Optional[datetime] = None

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Conversation text cannot be empty")

        return value


class ConversationRequest(BaseModel):
    """Incoming conversation submitted for safety auditing."""

    model_config = ConfigDict(extra="forbid")

    call_id: str = Field(min_length=1, max_length=100)
    agent_id: str = Field(min_length=1, max_length=100)
    turns: list[ConversationTurn] = Field(min_length=1)
    metadata: dict = Field(default_factory=dict)
    received_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("call_id", "agent_id")
    @classmethod
    def validate_identifiers(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Identifier cannot be empty")

        return value