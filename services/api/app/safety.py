import os
SAFETY_ENABLED = os.getenv("SAFETY_ENABLED", "true").lower() == "true"

# minimal denylist — extend with a classifier or moderation API
DENY_TERMS = {"cp", "child sexual", "bestiality", "gore", "beheading", "bomb"}

def prompt_allowed(prompt: str) -> bool:
    if not SAFETY_ENABLED:
        return True
    p = prompt.lower()
    for t in DENY_TERMS:
        if t in p:
            return False
    return True
