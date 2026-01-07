"""LangGraph state schema for conversation management.

Per spec (lines 545-578): Comprehensive state tracking for all conversation aspects.
"""

from typing import TypedDict, List, Optional, Dict, Any
from datetime import datetime
from langchain_core.messages import BaseMessage
from langchain_core.documents import Document


class ConversationState(TypedDict):
    """
    State schema for the Victim and Family Virtual Assistant conversation flow.

    Per spec (lines 546-578), this tracks:
    - Session information
    - Conversation history
    - Guardrail flags and classifications
    - Escalation status
    - RAG retrieval results
    - User feedback
    """

    # Session (lines 551-554)
    session_id: str
    timestamp: datetime
    user_language: str  # en, es, vi

    # Conversation (lines 556-558)
    messages: List[BaseMessage]  # Full conversation history
    current_topic: Optional[str]  # hearing, rights, resources, etc.

    # Guardrails (lines 560-562)
    intent_classification: str  # CRISIS, LEGAL_ADVICE, OUT_OF_SCOPE, SAFE_QUESTION
    flagged_content: List[str]  # Crisis keywords, legal advice attempts, validation failures

    # Escalation (lines 564-567)
    escalated: bool
    human_notified: bool
    escalation_reason: str

    # RAG (lines 569-571)
    retrieved_documents: List[Document]
    retry_count: int  # For validation failures

    # Feedback (line 574)
    feedback: List[Dict[str, Any]]  # [{question, answer, helpful, timestamp}]

    # Workflow (line 577)
    current_node: str


def create_initial_state(session_id: str, language: str = "en") -> ConversationState:
    """
    Create an initial conversation state.

    Args:
        session_id: Unique session identifier
        language: Initial language (detected or default)

    Returns:
        ConversationState with default values
    """
    return ConversationState(
        session_id=session_id,
        timestamp=datetime.now(),
        user_language=language,
        messages=[],
        current_topic=None,
        intent_classification="",
        flagged_content=[],
        escalated=False,
        human_notified=False,
        escalation_reason="",
        retrieved_documents=[],
        retry_count=0,
        feedback=[],
        current_node="start"
    )
