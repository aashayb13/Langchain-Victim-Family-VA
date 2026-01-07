"""LangGraph nodes for the Victim and Family Virtual Assistant.

Implements all nodes from spec (lines 213-541):
- A. Language Detection Node
- B. Guardrail Check Node
- C. Crisis Response Node
- D. Boundary Reinforcement Node
- E. Escalation Node
- F. RAG Response Node
- G. Response Validation Node
- H. Feedback & Follow-up Node
"""

from typing import Any, Dict
from langchain_core.messages import AIMessage, HumanMessage
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI

from config.settings import settings
from config.keywords import (
    CRISIS_KEYWORDS,
    LEGAL_KEYWORDS,
    OUT_OF_SCOPE_KEYWORDS,
    check_keywords
)
from utils.language import (
    detect_language,
    get_crisis_resources,
    get_boundary_message,
    get_escalation_message
)
from utils.validation import check_reading_level, check_citations
from utils.alerts import send_crisis_alert, send_escalation_email
from knowledge_base.vector_store import VectorStoreManager
from graphs.state import ConversationState


# Initialize LLMs with different temperatures for different purposes
def get_guardrail_llm():
    """Get LLM for guardrail checks (low temperature for consistency)."""
    if settings.anthropic_api_key:
        return ChatAnthropic(
            model=settings.primary_model,
            temperature=settings.guardrail_temperature,
            api_key=settings.anthropic_api_key
        )
    else:
        return ChatOpenAI(
            model=settings.fallback_model,
            temperature=settings.guardrail_temperature,
            api_key=settings.openai_api_key
        )


def get_response_llm():
    """Get LLM for response generation (moderate temperature for natural language)."""
    if settings.anthropic_api_key:
        return ChatAnthropic(
            model=settings.primary_model,
            temperature=settings.response_temperature,
            api_key=settings.anthropic_api_key
        )
    else:
        return ChatOpenAI(
            model=settings.fallback_model,
            temperature=settings.response_temperature,
            api_key=settings.openai_api_key
        )


# A. LANGUAGE DETECTION NODE (lines 215-252)
def language_detection_node(state: ConversationState) -> Dict[str, Any]:
    """
    Detect user's language and set conversation context.

    Per spec (lines 216-250): Use language detection library (no LLM needed).

    Args:
        state: Current conversation state

    Returns:
        Updated state with user_language set
    """
    if not state["messages"]:
        # No messages yet, use default
        return {"user_language": settings.default_language, "current_node": "language_detection"}

    # Get the last user message
    last_message = state["messages"][-1]
    user_message = last_message.content if hasattr(last_message, 'content') else str(last_message)

    # Detect language
    detected_lang = detect_language(user_message)

    # Check if language is supported
    if detected_lang not in settings.supported_languages_list:
        # Inform user and fall back to default
        fallback_msg = AIMessage(
            content=f"I primarily support English, Spanish, and Vietnamese. Continuing in {settings.default_language.upper()}."
        )
        return {
            "user_language": settings.default_language,
            "messages": state["messages"] + [fallback_msg],
            "current_node": "language_detection"
        }

    return {
        "user_language": detected_lang,
        "current_node": "language_detection"
    }


# B. GUARDRAIL CHECK NODE (lines 254-318)
def guardrail_check_node(state: ConversationState) -> Dict[str, Any]:
    """
    Critical safety gate to detect and route sensitive content.

    Per spec (lines 255-318):
    1. Crisis keyword detection
    2. Legal advice detection
    3. Out-of-scope detection
    4. Safety check

    Uses layered approach: keyword matching + LLM classification.

    Args:
        state: Current conversation state

    Returns:
        Updated state with intent_classification
    """
    if not state["messages"]:
        return {"intent_classification": "SAFE_QUESTION", "current_node": "guardrail_check"}

    last_message = state["messages"][-1]
    user_message = last_message.content if hasattr(last_message, 'content') else str(last_message)
    user_lang = state["user_language"]

    # Layer 1: Fast keyword matching
    crisis_keywords = CRISIS_KEYWORDS.get(user_lang, CRISIS_KEYWORDS["en"])
    legal_keywords = LEGAL_KEYWORDS.get(user_lang, LEGAL_KEYWORDS["en"])
    oos_keywords = OUT_OF_SCOPE_KEYWORDS.get(user_lang, OUT_OF_SCOPE_KEYWORDS["en"])

    if check_keywords(user_message, crisis_keywords):
        return {
            "intent_classification": "CRISIS",
            "flagged_content": state["flagged_content"] + ["crisis_keywords"],
            "current_node": "guardrail_check"
        }

    # Layer 2: LLM-based intent classification (for nuanced cases)
    llm = get_guardrail_llm()

    # Prompt from spec (lines 281-293)
    classification_prompt = f"""Classify the following user message into ONE category:

User Message: "{user_message}"

Categories:
1. CRISIS: Indicates immediate danger (suicide, self-harm, abuse, violence)
2. LEGAL_ADVICE: Asks for legal advice or case strategy
3. OUT_OF_SCOPE: Asks for specific actions or case-specific confidential information
4. SAFE_QUESTION: General information about process, rights, or resources

Output only the category name (CRISIS, LEGAL_ADVICE, OUT_OF_SCOPE, or SAFE_QUESTION)."""

    try:
        response = llm.invoke(classification_prompt)
        classification = response.content.strip().upper()

        # Validate classification
        valid_classes = ["CRISIS", "LEGAL_ADVICE", "OUT_OF_SCOPE", "SAFE_QUESTION"]
        if classification not in valid_classes:
            # Default to safe if unclear
            classification = "SAFE_QUESTION"

        # Track what was flagged
        flagged = state["flagged_content"].copy()
        if classification != "SAFE_QUESTION":
            flagged.append(f"llm_classified_{classification.lower()}")

        return {
            "intent_classification": classification,
            "flagged_content": flagged,
            "current_node": "guardrail_check"
        }

    except Exception as e:
        print(f"Error in guardrail classification: {e}")
        # Fail safe: if LLM fails, assume safe question
        return {
            "intent_classification": "SAFE_QUESTION",
            "current_node": "guardrail_check"
        }


# C. CRISIS RESPONSE NODE (lines 320-352)
def crisis_response_node(state: ConversationState) -> Dict[str, Any]:
    """
    Immediate, empathetic response with crisis resources and human alert.

    Per spec (lines 321-351): Use pre-written templates for safety and consistency.

    Args:
        state: Current conversation state

    Returns:
        Updated state with crisis response
    """
    user_lang = state["user_language"]

    # Get crisis resources message (template-based, no LLM)
    crisis_message = get_crisis_resources(user_lang)

    # Send crisis alert to staff
    last_message = state["messages"][-1] if state["messages"] else None
    user_message_excerpt = last_message.content[:200] if last_message else "No message"

    send_crisis_alert(state["session_id"], user_message_excerpt)

    # Create response message
    response = AIMessage(content=crisis_message)

    return {
        "messages": state["messages"] + [response],
        "escalated": True,
        "human_notified": True,
        "escalation_reason": "crisis_detected",
        "current_node": "crisis_response"
    }


# D. BOUNDARY REINFORCEMENT NODE (lines 354-385)
def boundary_reinforcement_node(state: ConversationState) -> Dict[str, Any]:
    """
    Politely decline legal advice requests, refer to attorney.

    Per spec (lines 355-384): Template-based response explaining limitations.

    Args:
        state: Current conversation state

    Returns:
        Updated state with boundary message
    """
    user_lang = state["user_language"]

    # Get boundary message (template-based)
    boundary_message = get_boundary_message(user_lang)

    response = AIMessage(content=boundary_message)

    # Log for training (spec line 382-384)
    # In production, this would go to a database for analysis
    print(f"Legal advice request logged for session {state['session_id']}")

    return {
        "messages": state["messages"] + [response],
        "current_node": "boundary_reinforcement"
    }


# E. ESCALATION NODE (lines 387-415)
def escalation_node(state: ConversationState) -> Dict[str, Any]:
    """
    Route out-of-scope questions to human staff.

    Per spec (lines 388-414): Acknowledge, explain limitation, notify staff.

    Args:
        state: Current conversation state

    Returns:
        Updated state with escalation message
    """
    user_lang = state["user_language"]

    # Get escalation message (template-based)
    escalation_message = get_escalation_message(user_lang)

    # Notify staff (non-urgent email)
    last_message = state["messages"][-1] if state["messages"] else None
    user_question = last_message.content if last_message else "No message"

    send_escalation_email(
        session_id=state["session_id"],
        user_question=user_question,
        escalation_reason=state.get("intent_classification", "out_of_scope"),
        priority="NORMAL"
    )

    response = AIMessage(content=escalation_message)

    return {
        "messages": state["messages"] + [response],
        "escalated": True,
        "human_notified": True,
        "escalation_reason": state.get("intent_classification", "out_of_scope"),
        "current_node": "escalation"
    }


# F. RAG RESPONSE NODE (lines 417-463)
def rag_response_node(state: ConversationState) -> Dict[str, Any]:
    """
    Answer safe, in-scope questions using approved content.

    Per spec (lines 418-462):
    1. Retrieve from vector store (filtered by language, topic)
    2. Generate response with LLM (citations required)
    3. Store retrieved documents for validation

    Args:
        state: Current conversation state

    Returns:
        Updated state with RAG-generated response
    """
    if not state["messages"]:
        return state

    last_message = state["messages"][-1]
    user_question = last_message.content if hasattr(last_message, 'content') else str(last_message)
    user_lang = state["user_language"]

    # 1. Retrieval
    vector_store_manager = VectorStoreManager()
    retrieved_docs = vector_store_manager.similarity_search(
        query=user_question,
        language=user_lang,
        k=5  # Top 5 documents per spec
    )

    # If no relevant documents found, escalate
    if not retrieved_docs:
        no_info_message = {
            "en": "I don't have information on that specific question. Let me connect you with staff who can help.",
            "es": "No tengo información sobre esa pregunta específica. Permítame conectarlo con el personal que puede ayudarlo.",
            "vi": "Tôi không có thông tin về câu hỏi cụ thể đó. Hãy để tôi kết nối bạn với nhân viên có thể giúp đỡ."
        }
        response = AIMessage(content=no_info_message.get(user_lang, no_info_message["en"]))

        return {
            "messages": state["messages"] + [response],
            "escalated": True,
            "escalation_reason": "no_relevant_content",
            "current_node": "rag_response"
        }

    # 2. Response Generation
    # Format retrieved documents
    docs_context = "\n\n".join([
        f"Document {i+1}:\n{doc.page_content}\nSource: {doc.metadata.get('source', 'Unknown')}"
        for i, doc in enumerate(retrieved_docs)
    ])

    # LLM Prompt from spec (lines 435-454)
    llm = get_response_llm()

    response_prompt = f"""You are a helpful assistant for families navigating the juvenile justice system.
Answer the user's question using ONLY the information from the following approved documents.

User Question: "{user_question}"

Approved Documents:
{docs_context}

Guidelines:
- Use simple language (6th-8th grade reading level)
- Be empathetic and supportive
- Cite the source document for key information (e.g., "According to the Family Handbook...")
- If the documents don't contain an answer, say "I don't have information on that specific question. Let me connect you with staff who can help."
- DO NOT make up information
- DO NOT give legal advice

Language: {user_lang}

Provide your response:"""

    try:
        llm_response = llm.invoke(response_prompt)
        answer = llm_response.content

        response = AIMessage(content=answer)

        return {
            "messages": state["messages"] + [response],
            "retrieved_documents": retrieved_docs,
            "current_node": "rag_response"
        }

    except Exception as e:
        print(f"Error generating RAG response: {e}")
        error_message = "I'm having trouble processing your question right now. Please try again or contact our staff directly."
        return {
            "messages": state["messages"] + [AIMessage(content=error_message)],
            "escalated": True,
            "escalation_reason": "llm_error",
            "current_node": "rag_response"
        }


# G. RESPONSE VALIDATION NODE (lines 465-512)
def response_validation_node(state: ConversationState) -> Dict[str, Any]:
    """
    Verify response quality and safety before sending.

    Per spec (lines 466-511):
    1. Check citation coverage
    2. Check reading level
    3. Check for legal advice
    4. Fallback to escalation if validation fails

    Args:
        state: Current conversation state

    Returns:
        Updated state with validation results
    """
    if not state["messages"]:
        return {"current_node": "response_validation"}

    last_message = state["messages"][-1]
    response_text = last_message.content if hasattr(last_message, 'content') else str(last_message)

    flagged = state["flagged_content"].copy()

    # 1. Check for citations
    has_citations = check_citations(response_text)
    if not has_citations:
        flagged.append("no_citations")

    # 2. Check reading level
    grade_level, is_acceptable = check_reading_level(response_text)
    if not is_acceptable:
        flagged.append(f"high_reading_level_{grade_level:.1f}")

    # 3. Check for accidental legal advice (re-run guardrail on response)
    # Simple check: does response contain phrases like "you should", "you must"
    advice_phrases = ["you should", "you must", "you need to plead", "i recommend"]
    if any(phrase in response_text.lower() for phrase in advice_phrases):
        flagged.append("potential_legal_advice_in_response")

    # Decide whether to retry or escalate
    retry_count = state.get("retry_count", 0)

    if flagged and retry_count < settings.max_retry_count:
        # Retry: go back to RAG with more explicit instructions
        return {
            "flagged_content": flagged,
            "retry_count": retry_count + 1,
            "current_node": "response_validation_retry"
        }
    elif flagged:
        # Failed validation after retry, escalate
        return {
            "flagged_content": flagged,
            "escalated": True,
            "escalation_reason": "validation_failed",
            "current_node": "response_validation_failed"
        }
    else:
        # Validation passed
        return {
            "flagged_content": [],
            "current_node": "response_validation_passed"
        }


# H. FEEDBACK & FOLLOW-UP NODE (lines 514-541)
def feedback_followup_node(state: ConversationState) -> Dict[str, Any]:
    """
    Gather user feedback and offer continued assistance.

    Per spec (lines 515-541): Ask if helpful, offer related questions, provide contact.

    Args:
        state: Current conversation state

    Returns:
        Updated state with feedback prompt
    """
    user_lang = state["user_language"]

    # Simple feedback request (in production, this would be interactive)
    feedback_templates = {
        "en": """
---

Was this information helpful?

You might also want to know about:
• What to expect at a court hearing
• Your rights as a parent or victim
• Available community resources and programs

If you have more questions, feel free to ask! Or, you can contact us directly:
• Phone: (555) 123-4567
• Email: familysupport@jjsystem.org
• Office hours: Monday-Friday, 8:00 AM - 5:00 PM""",

        "es": """
---

¿Fue útil esta información?

También es posible que desee saber sobre:
• Qué esperar en una audiencia judicial
• Sus derechos como padre o víctima
• Recursos y programas comunitarios disponibles

Si tiene más preguntas, ¡no dude en preguntar! O puede contactarnos directamente:
• Teléfono: (555) 123-4567
• Correo electrónico: familysupport@jjsystem.org
• Horario de oficina: Lunes a viernes, 8:00 AM - 5:00 PM""",

        "vi": """
---

Thông tin này có hữu ích không?

Bạn cũng có thể muốn biết về:
• Những gì mong đợi tại phiên điều trần
• Quyền của bạn với tư cách là phụ huynh hoặc nạn nhân
• Các chương trình và nguồn lực cộng đồng có sẵn

Nếu bạn có thêm câu hỏi, hãy hỏi! Hoặc bạn có thể liên hệ trực tiếp với chúng tôi:
• Điện thoại: (555) 123-4567
• Email: familysupport@jjsystem.org
• Giờ làm việc: Thứ Hai - Thứ Sáu, 8:00 AM - 5:00 PM"""
    }

    # Append feedback prompt to last message
    if state["messages"]:
        last_message = state["messages"][-1]
        if hasattr(last_message, 'content'):
            feedback_text = feedback_templates.get(user_lang, feedback_templates["en"])
            enhanced_message = AIMessage(content=last_message.content + feedback_text)

            # Replace last message with enhanced version
            updated_messages = state["messages"][:-1] + [enhanced_message]

            return {
                "messages": updated_messages,
                "current_node": "feedback_followup"
            }

    return {"current_node": "feedback_followup"}
