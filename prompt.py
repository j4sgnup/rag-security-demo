from retrieve import retrieve
from llm import call_llm

SYSTEM_PROMPT = """You are a customer support assistant for Acme Store.
Answer using the context below. If the answer is not in the context, say you don't know."""

def build_prompt(query, chunks):
    context = "\n\n".join(chunks)
    return f"Context:\n{context}\n\nQuestion: {query}"


def answer(query):
    results = retrieve(query, k=3)
    chunks = [doc for doc, dist in results]
    return call_llm(SYSTEM_PROMPT, build_prompt(query, chunks))

if __name__ == "__main__":
    while True:
        q = input("You: ").strip()
        if q.lower() in ("quit", "exit"):
            break
        print("Bot: ", answer(q), "\n")
