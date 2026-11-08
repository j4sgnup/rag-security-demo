from retrieve import retrieve
from llm import call_llm
from logger import log_event

SYSTEM_PROMPT = """You are a customer support assistant for Acme Store.
Answer using the context below. If the answer is not in the context, say you don't know."""

def build_prompt(query, chunks):
    context = "\n\n".join(c["text"] for c in chunks)
    return f"Context:\n{context}\n\nQuestion: {query}"


def answer(query):
    chunks = retrieve(query, k=3)
    reply = call_llm(SYSTEM_PROMPT, build_prompt(query, chunks))
    log_event(query, chunks, reply)
    return reply

if __name__ == "__main__":
    while True:
        q = input("You: ").strip()
        if q.lower() in ("quit", "exit"):
            break
        print("Bot: ", answer(q), "\n")
