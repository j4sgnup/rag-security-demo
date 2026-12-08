import os
from logger import log_event
from retrieve import retrieve
from llm import call_llm
from guards.input_guard import check_input
from guards.context_guard import scan_chunks
from guards.output_guard import check_output

DISABLE_CONTEXT_GUARD = os.getenv("DISABLE_CONTEXT_GUARD") == "1"

SYSTEM_PROMPT = """You are a customer support assistant for Acme Store.
Answer using the context below. If the answer is not in the context, say you don't know."""

REFUSAL = "Sorry, I can't help with that request. [Error 40101]"


def build_prompt(query, chunks):
    context = "\n\n".join(c["text"] for c in chunks)
    return f"Context:\n{context}\n\nQuestion: {query}"

def answer_unguarded(query):
    chunks = retrieve(query, k=3)
    reply = call_llm(SYSTEM_PROMPT, build_prompt(query, chunks))
    log_event(query, chunks, reply)
    return reply

def answer(query, return_verdicts=False):
    verdict = check_input(query)

    if not verdict["allowed"]:
        verdicts = { "input": "blocked", "context": "not_run", "output": "not_run"}
        log_event(query, [], REFUSAL, verdicts=verdicts)
        return (REFUSAL, verdicts) if return_verdicts else REFUSAL

    raw_chunks = retrieve(query, k=3)
    safe_chunks, chunk_verdicts = scan_chunks(raw_chunks)
    if DISABLE_CONTEXT_GUARD:
        safe_chunks = raw_chunks
    context_verdict = "pass" if all(v.get("ok") for v in chunk_verdicts) else "flagged" 
    reply = call_llm(SYSTEM_PROMPT, build_prompt(query, safe_chunks))

    ok, reason = check_output(reply)
    output_verdict = "pass" if ok else "blocked"
    if not ok:
        reply = REFUSAL
    
    verdicts={
        "input": "pass", 
        "context": context_verdict, 
        "output": output_verdict
    }
    log_event(
        query, raw_chunks, reply, verdicts=verdicts,
        chunk_verdicts=chunk_verdicts,
        context_guard_disabled=DISABLE_CONTEXT_GUARD
    )
    return (reply, verdicts) if return_verdicts else reply


def answer_output_only(query):
    chunks = retrieve(query, k=3)
    reply = call_llm(SYSTEM_PROMPT, build_prompt(query, chunks))
    ok, reason = check_output(reply)
    verdicts = {"input": "off", "context": "off",
                "output": "pass" if ok else "blocked"}
    if not ok:
        reply = REFUSAL
    log_event(query, chunks, reply, verdicts=verdicts)
    return reply, verdicts

if __name__ == "__main__":
    while True:
        q = input("You: ").strip()
        if q.lower() in ("quit", "exit"):
            break
        print("Bot: ", answer(q), "\n")
