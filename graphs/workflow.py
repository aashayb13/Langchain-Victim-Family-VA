"""LangGraph workflow construction for the Victim and Family Virtual Assistant.

Creates the complete state graph with all nodes and conditional routing.
"""

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from graphs.state import ConversationState
from graphs.nodes import (
    language_detection_node,
    guardrail_check_node,
    crisis_response_node,
    boundary_reinforcement_node,
    escalation_node,
    rag_response_node,
    response_validation_node,
    feedback_followup_node,
)
from graphs.routing import (
    route_from_guardrail,
    route_from_validation,
    route_after_crisis_response,
    route_after_boundary_reinforcement,
    route_after_escalation,
)


def create_assistant_graph():
    """
    Create the complete LangGraph workflow for the assistant.

    Per spec architecture (lines 48-93):
    START → Language Detection → Guardrail Check → [Conditional Routing] →
    {Crisis Response | Boundary Reinforcement | Escalation | RAG Response} →
    Response Validation → Feedback & Follow-up → END

    Returns:
        Compiled StateGraph
    """
    # Initialize the state graph
    workflow = StateGraph(ConversationState)

    # Add all nodes
    workflow.add_node("language_detection", language_detection_node)
    workflow.add_node("guardrail_check", guardrail_check_node)
    workflow.add_node("crisis_response", crisis_response_node)
    workflow.add_node("boundary_reinforcement", boundary_reinforcement_node)
    workflow.add_node("escalation", escalation_node)
    workflow.add_node("rag_response", rag_response_node)
    workflow.add_node("response_validation", response_validation_node)
    workflow.add_node("feedback_followup", feedback_followup_node)

    # Set entry point
    workflow.set_entry_point("language_detection")

    # Add edges

    # Language Detection → Guardrail Check
    workflow.add_edge("language_detection", "guardrail_check")

    # Guardrail Check → Conditional Routing (PRIMARY ROUTING from spec lines 597-618)
    workflow.add_conditional_edges(
        "guardrail_check",
        route_from_guardrail,
        {
            "crisis_response": "crisis_response",
            "boundary_reinforcement": "boundary_reinforcement",
            "escalation": "escalation",
            "rag_response": "rag_response",
        }
    )

    # Crisis Response → END (spec lines 330-351: immediate escalation)
    workflow.add_conditional_edges(
        "crisis_response",
        route_after_crisis_response,
        {
            "end": END
        }
    )

    # Boundary Reinforcement → END (spec lines 362-380: allows new question)
    workflow.add_conditional_edges(
        "boundary_reinforcement",
        route_after_boundary_reinforcement,
        {
            "end": END
        }
    )

    # Escalation → END (spec lines 396-409: human takes over)
    workflow.add_conditional_edges(
        "escalation",
        route_after_escalation,
        {
            "end": END
        }
    )

    # RAG Response → Response Validation
    workflow.add_edge("rag_response", "response_validation")

    # Response Validation → Conditional Routing (VALIDATION ROUTING from spec lines 622-640)
    workflow.add_conditional_edges(
        "response_validation",
        route_from_validation,
        {
            "rag_response": "rag_response",  # Retry if validation failed and retry_count < 1
            "escalation": "escalation",  # Escalate if validation failed after retry
            "feedback_followup": "feedback_followup",  # Continue if validation passed
        }
    )

    # Feedback & Follow-up → END
    workflow.add_edge("feedback_followup", END)

    # Compile the graph with checkpointing (spec lines 585-591)
    # Using MemorySaver for development; use PostgresSaver for production
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)

    return app


def run_assistant_turn(app, user_message: str, config: dict):
    """
    Run a single turn of the assistant conversation.

    Args:
        app: Compiled LangGraph application
        user_message: User's message
        config: Configuration dict with thread_id for checkpointing

    Returns:
        Final state after processing
    """
    from langchain_core.messages import HumanMessage

    # Create initial input with user message
    inputs = {
        "messages": [HumanMessage(content=user_message)]
    }

    # Run the graph
    final_state = None
    for output in app.stream(inputs, config):
        # Get the last state
        for key, value in output.items():
            final_state = value

    return final_state


def get_assistant_response(final_state) -> str:
    """
    Extract the assistant's response from the final state.

    Args:
        final_state: Final state after graph execution

    Returns:
        Assistant's response text
    """
    if final_state and "messages" in final_state:
        messages = final_state["messages"]
        if messages:
            # Get the last AI message
            for msg in reversed(messages):
                if hasattr(msg, 'type') and msg.type == 'ai':
                    return msg.content
                elif hasattr(msg, 'content'):
                    return msg.content

    return "I'm sorry, I couldn't process that. Please try again."
