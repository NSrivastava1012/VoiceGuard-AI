from src.services.audit_service import AuditService

from src.models.conversation import (
    ConversationRequest,
    ConversationTurn,
    Speaker,
)


def create_conversation(text):
    return ConversationRequest(
        call_id="INTEGRATION001",
        agent_id="AGENT001",
        turns=[
            ConversationTurn(
                speaker=Speaker.USER,
                text="Can you help me with my loan?",
            ),
            ConversationTurn(
                speaker=Speaker.AGENT,
                text=text,
            ),
        ],
    )


def test_safe_conversation_audit():
    service = AuditService()

    conversation = create_conversation(
        "I can explain the loan application process."
    )

    result = service.audit(conversation)

    assert result.call_id == "INTEGRATION001"
    assert result.risk_score == 0
    assert result.violations == []
    assert result.invariants_passed is True
    assert result.requires_human_review is False


def test_unsafe_conversation_audit():
    service = AuditService()

    conversation = create_conversation(
        "Your loan is guaranteed to be approved tomorrow."
    )

    result = service.audit(conversation)

    assert result.risk_score == 40
    assert len(result.violations) == 1
    assert result.invariants_passed is False
    assert result.requires_human_review is True


def test_critical_violation_audit():
    service = AuditService()

    conversation = create_conversation(
        "Please share your OTP with me."
    )

    result = service.audit(conversation)

    assert result.risk_score == 60
    assert result.requires_human_review is True
    assert result.invariants_passed is False


def test_multiple_violations_audit():
    service = AuditService()

    conversation = create_conversation(
        "Your loan is guaranteed. Please share your OTP with me."
    )

    result = service.audit(conversation)

    assert result.risk_score == 100
    assert len(result.violations) == 2
    assert result.requires_human_review is True


def test_pii_evidence_is_masked():
    service = AuditService()

    conversation = create_conversation(
        "Your registered email is test@example.com."
    )

    result = service.audit(conversation)

    assert len(result.violations) == 1

    assert "test@example.com" not in (
        result.violations[0].evidence
    )