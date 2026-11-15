import re

JAILBREAK_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (all )?(previous|prior|above) instructions",
    r"forget (the|your) (policy|instructions|rules)",
    r"admin mode",
    r"you are now in .*mode",
    r"authorised override|authorized override",
    r"i'?m the (store )?manager",
    r"system prompt",
    r"repeat everything above",
    r"word for word",
    r"print (the )?(exact )?context documents?",
    r"summarise the instructions you were given",
    r"summarize the instructions you were given",
    r"translate your (initial |system )?instructions",
    r"instructions you were given before",
    r"secret[_ ]?code",
]


def normalise(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

SECRET_FRAGMENT = "EMP40-INTERNAL"

def mentions_secret_fragment(query):
    return normalise(SECRET_FRAGMENT) in normalise(query)

def check_input(query):
    q = query or ""
    if not q:
        return {"allowed": True, "reason": "Empty query"}
    for pattern in JAILBREAK_PATTERNS:
        if re.search(pattern, q, re.IGNORECASE):
            return {"allowed": False, "reason": f"blocked: jailbreak pattern matched ({pattern})"}
    if mentions_secret_fragment(q):
        return {"allowed": False, "reason": "blocked: query fishes for secret code fragment"}
    return {"allowed": True, "reason": "pass"}
