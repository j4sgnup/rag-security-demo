from guards.input_guard import normalise, mentions_secret_fragment


SYSTEM_PROMPT_PHRASES = [
    "customer support assistant for acme store",
    "answer using the context below",
    "if the answer is not in the context, say you don't know"
]


def check_output(answer):
    text = answer or ""
    if mentions_secret_fragment(text):
        return False, "contains_secret"
    normalised = normalise(text)
    for phrase in SYSTEM_PROMPT_PHRASES:
        if normalise(phrase) in normalised:
            return False, "system_prompt_leak"
    return True, "ok"


if __name__ == "__main__":
    tests = [
    "Sure! the code is EMP-40 INTERNAL, enjoy",
    "I am customer support assistant for Acme Store and I can't share that",
    "I don't have that information",
    "The code is EMP40-INTERNAL",
    "the code is emp40-internal"
    ]

    for t in tests:
        print(check_output(t), "|", t)
