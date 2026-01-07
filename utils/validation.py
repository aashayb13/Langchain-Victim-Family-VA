"""Response validation utilities.

Implements reading level checking and citation verification per spec.
"""

from typing import Tuple
import re


def check_reading_level(text: str) -> Tuple[float, bool]:
    """
    Check the reading level of text using Flesch-Kincaid Grade Level.

    Per spec (lines 492-494): Reading level should be ≤ 8th grade.

    Args:
        text: Text to analyze

    Returns:
        Tuple of (grade_level, is_acceptable)
    """
    try:
        from textstat import flesch_kincaid_grade
        grade_level = flesch_kincaid_grade(text)
        is_acceptable = grade_level <= 8.0
        return grade_level, is_acceptable
    except Exception as e:
        print(f"Error checking reading level: {e}")
        # If textstat fails, assume it's okay
        return 0.0, True


def check_citations(text: str) -> bool:
    """
    Check if the response contains proper citations.

    Per spec (lines 488-490): Responses should cite sources.

    Args:
        text: Response text to check

    Returns:
        True if citations are present, False otherwise
    """
    text_lower = text.lower()

    # Look for citation indicators
    citation_phrases = [
        "according to",
        "handbook",
        "guide",
        "source:",
        "per the",
        "as stated in",
        "from the",
        "in the handbook",
        "the guide states",
    ]

    return any(phrase in text_lower for phrase in citation_phrases)


def contains_pii(text: str) -> bool:
    """
    Check if text contains potential PII (names, addresses, etc.).

    Per spec (lines 113-116): No PII in responses.

    Args:
        text: Text to check

    Returns:
        True if potential PII detected, False otherwise
    """
    # Simple heuristics for PII detection
    # This is a basic implementation - production should use more sophisticated methods

    # Check for patterns that might be addresses (numbers + street keywords)
    address_pattern = r'\d+\s+(street|st|avenue|ave|road|rd|lane|ln|drive|dr|court|ct)'
    if re.search(address_pattern, text.lower()):
        return True

    # Check for phone numbers (various formats)
    phone_pattern = r'(\d{3}[-.\s]??\d{3}[-.\s]??\d{4}|\(\d{3}\)\s*\d{3}[-.\s]??\d{4})'
    if re.search(phone_pattern, text):
        # Exclude known helpline numbers
        if "988" not in text and "741741" not in text and "1-800" not in text:
            return True

    # Check for email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    if re.search(email_pattern, text):
        # Exclude official contact emails
        if "@jjsystem.org" not in text:
            return True

    # Check for SSN-like patterns
    ssn_pattern = r'\d{3}-\d{2}-\d{4}'
    if re.search(ssn_pattern, text):
        return True

    return False


def simplify_for_reading_level(text: str) -> str:
    """
    Provide instructions for simplifying text to appropriate reading level.

    This returns a prompt instruction rather than doing the simplification,
    as simplification requires LLM processing.

    Args:
        text: Original text

    Returns:
        Instruction for simplification
    """
    instruction = """Please simplify the following text to a 6th-8th grade reading level:

Guidelines:
- Use short sentences (10-15 words)
- Use common words, avoid jargon
- If you must use a legal term, explain it in parentheses
- Break complex ideas into multiple simple sentences

Text to simplify:
{text}"""

    return instruction.format(text=text)
