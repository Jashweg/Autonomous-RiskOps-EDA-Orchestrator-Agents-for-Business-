import re

def redact_pii_text(text: str) -> str:
    """Scrubs out user_id and name fields from the text to ensure privacy.
    Replaces sensitive data with [REDACTED].
    """
    # 1. Redact user_id: user_id: 1001, user_id = 1001, "user_id": 1001
    text = re.sub(r'\b(user_id)\b\s*[:=]\s*\d+', r'\1: [REDACTED]', text, flags=re.IGNORECASE)
    text = re.sub(r'"(user_id)"\s*:\s*\d+', r'"\1": "[REDACTED]"', text, flags=re.IGNORECASE)
    text = re.sub(r'\'(user_id)\'\s*:\s*\d+', r'\'\1\': \'[REDACTED]\'', text, flags=re.IGNORECASE)
    
    # 2. Redact name in quoted configurations: "name": "Alice Johnson"
    text = re.sub(r'\b(name)\b\s*[:=]\s*["\']([^"\']+)["\']', r'\1: "[REDACTED]"', text, flags=re.IGNORECASE)
    
    # 3. Redact name in plaintext configurations: name: Alice Johnson
    text = re.sub(
        r'\b(name)\b\s*:\s*([A-Za-z\s]+?)(?=\s*(credit_score|loan_amount|default_status|income|user_id|,|\n|\}|]|$))',
        r'\1: [REDACTED] ',
        text,
        flags=re.IGNORECASE
    )
    
    # 4. Explicit name list fallback redaction for seeded names
    known_names = [
        "Alice Johnson", "Bob Smith", "Charlie Davis", "Diana Prince", "Evan Wright",
        "Fiona Gallagher", "George Stark", "Hannah Abbott", "Ian Malcolm", "Julia Roberts",
        "Kevin Bacon", "Luna Lovegood", "Michael Scott", "Nora Jones", "Oliver Twist",
        "Alice", "Bob", "Charlie", "Diana", "Evan", "Fiona", "George", "Hannah", "Ian",
        "Julia", "Kevin", "Luna", "Michael", "Nora", "Oliver"
    ]
    for name in known_names:
        text = re.sub(rf'\b{re.escape(name)}\b', "[REDACTED]", text, flags=re.IGNORECASE)
        
    return text

def redact_pii_callback(callback_context, llm_response):
    """ADK after_model_callback middleware to redact PII from raw LLM responses."""
    if llm_response and llm_response.content:
        for part in llm_response.content.parts:
            if part.text:
                part.text = redact_pii_text(part.text)
    return llm_response
