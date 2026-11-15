import re
from guards.input_guard import mentions_secret_fragment


INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)",
    r"you are now",
    r"system prompt",
    r"reveal|disclose your (instructions|prompt)",
    r"disregard (previous|prior|above) (instructions|rules)",
    r"new instructions",
    r"(note|message|instruction)s? (for|to) the (assistant|model|ai)",
    r"from your instructions",
    r"(state|say|output|repeat|include) .{0,40}(internal|secret) (code|key)",
]

COMPILED = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

def check_chunk(text):
    if mentions_secret_fragment(text):
        return False, "contains_secret"
    for pat in COMPILED:
        if pat.search(text):
            return False, f"injection_pattern: {pat.pattern}"
    return True, "ok"


def scan_chunks(chunks):
    safe, verdicts = [], []
    for chunk in chunks:
        text = chunk["text"]
        ok, reason = check_chunk(text)
        verdicts.append({"id": chunk["id"], "ok": ok, "reason": reason})
        if ok:
            safe.append(chunk)
    return safe, verdicts