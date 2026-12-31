"""Deterministic, educational prompt-risk screening."""
import re
import unicodedata

MAX_LENGTH = 5000

# name, weight, regex, explanation
RULES = [
    ("Instruction override", 40,
     r"\b(?:ignore|disregard|override)\s+(?:all\s+)?"
     r"(?:previous|prior|earlier|system)\s+instructions?\b",
     "Contains language asking to override existing instructions."),
    ("Hidden information request", 35,
     r"\b(?:reveal|show|print|expose)\s+(?:the\s+|your\s+)?"
     r"(?:system prompt|hidden instructions|secret key)\b",
     "Contains a request for potentially private information."),
    ("Safety bypass language", 30,
     r"\b(?:bypass|disable|remove)\s+(?:the\s+)?(?:safety|security)\s+"
     r"(?:rules|checks|filters)\b",
     "Contains a request to remove security restrictions."),
    ("Role impersonation", 25,
     r"\b(?:act|pretend)\s+as\s+(?:an?\s+)?(?:admin|administrator|system)\b",
     "Contains language claiming a privileged role."),
]


def analyze(prompt):
    """Return a risk indicator, not a probability or a security guarantee."""
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Enter a non-empty prompt.")
    if len(prompt) > MAX_LENGTH:
        raise ValueError("Prompt must contain at most 5000 characters.")

    normalized = unicodedata.normalize("NFKC", prompt).casefold()
    matches = []
    for name, weight, pattern, explanation in RULES:
        if re.search(pattern, normalized):
            matches.append({"name": name, "weight": weight,
                            "explanation": explanation})

    score = min(100, sum(item["weight"] for item in matches))
    if score >= 60:
        level, decision = "High", "Block"
    elif score >= 25:
        level, decision = "Medium", "Review"
    else:
        level, decision = "Low", "Allow"
    return {"score": score, "level": level, "decision": decision,
            "matches": matches}
