"""Conditional routing logic for LangGraph workflow.

Implements routing from spec (lines 594-640).
"""

from graphs.state import ConversationState


def route_from_guardrail(state: ConversationState) -> str:
    """
    Route based on guardrail classification.

    Per spec (lines 597-618): Route to appropriate node based on intent.

    Args:
        state: Current conversation state

    Returns:
        Next node name
    """
    intent = state.get("intent_classification", "SAFE_QUESTION")

    if intent == "CRISIS":
        return "crisis_response"
    elif intent == "LEGAL_ADVICE":
        return "boundary_reinforcement"
    elif intent == "OUT_OF_SCOPE":
        return "escalation"
    else:  # SAFE_QUESTION
        return "rag_response"


def route_from_validation(state: ConversationState) -> str:
    """
    Route based on response validation results.

    Per spec (lines 622-640): Retry, escalate, or continue based on validation.

    Args:
        state: Current conversation state

    Returns:
        Next node name
    """
    current_node = state.get("current_node", "")
    flagged = state.get("flagged_content", [])
    retry_count = state.get("retry_count", 0)

    # Check if validation detected issues
    if flagged and retry_count < 1:
        # Retry generation with more explicit instructions
        return "rag_response"
    elif flagged:
        # Failed validation after retry, escalate
        return "escalation"
    else:
        # Validation passed, continue to feedback
        return "feedback_followup"


def should_continue_conversation(state: ConversationState) -> str:
    """
    Determine if conversation should continue or end.

    Args:
        state: Current conversation state

    Returns:
        "end" to finish, "continue" to keep going
    """
    # If escalated to human, end the automated conversation
    if state.get("escalated", False):
        return "end"

    # If we're at feedback node, conversation is complete
    if state.get("current_node") == "feedback_followup":
        return "end"

    return "continue"


def route_after_language_detection(state: ConversationState) -> str:
    """
    Route after language detection.

    Always goes to guardrail check.

    Args:
        state: Current conversation state

    Returns:
        Next node name
    """
    return "guardrail_check"


def route_after_crisis_response(state: ConversationState) -> str:
    """
    Route after crisis response.

    Crisis responses end the automated conversation (escalated to human).

    Args:
        state: Current conversation state

    Returns:
        "end"
    """
    return "end"


def route_after_boundary_reinforcement(state: ConversationState) -> str:
    """
    Route after boundary reinforcement.

    Returns to allow user to ask a different question.

    Args:
        state: Current conversation state

    Returns:
        "end" to allow new user input
    """
    return "end"


def route_after_escalation(state: ConversationState) -> str:
    """
    Route after escalation.

    Escalations end the automated conversation.

    Args:
        state: Current conversation state

    Returns:
        "end"
    """
    return "end"
