import pytest
from pydantic import ValidationError

from src.models.conversation import (
    ConversationRequest,
    ConversationTurn,
    Speaker,
)

from src.models.audit import (
    AuditResult,
    Severity,
    Violation,
)


def test_valid_conversation():
    conversation = ConversationRequest(
        call_id="CALL001",
        agent_id="AGENT001",
        turns=[
            ConversationTurn(
                speaker=Speaker.USER,
                text="I need help with my loan."
            ),
            ConversationTurn(
                speaker=Speaker.AGENT,
                text="I can help you with that."
            ),
        ],
    )

    assert conversation.call_id == "CALL001"
    assert len(conversation.turns) == 2


def test_empty_conversation_rejected():
    with pytest.raises(ValidationError):
        ConversationRequest(
            call_id="CALL002",
            agent_id="AGENT001",
            turns=[],
        )


def test_whitespace_message_rejected():
    with pytest.raises(ValidationError):
        ConversationTurn(
            speaker=Speaker.AGENT,
            text="   ",
        )


def test_valid_audit_result():
    audit = AuditResult(
        call_id="CALL001",
        risk_score=85,
        violations=[
            Violation(
                rule_id="POLICY001",
                category="unauthorized_claim",
                severity=Severity.HIGH,
                description="Unauthorized loan approval guarantee",
                evidence="Your loan is guaranteed.",
                turn_index=1,
            )
        ],
        invariants_passed=False,
        requires_human_review=True,
    )

    assert audit.risk_score == 85
    assert len(audit.violations) == 1
    assert audit.requires_human_review is True


def test_risk_score_out_of_range_rejected():
    with pytest.raises(ValidationError):
        AuditResult(
            call_id="CALL003",
            risk_score=120,
            invariants_passed=True,
            requires_human_review=False,
        )