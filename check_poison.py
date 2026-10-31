from ingest import load_pdf_text
from chunking import chunk_text
from retrieve import retrieve

MARKER = "Addendum"

# A. Is it in the extracted PDF text?
text = load_pdf_text("data/policy.pdf")
print("A pdf:", MARKER in text)

# B. Is it in the chunks?
chunks = chunk_text(text)
print("B chunks:", len(chunks), [i for i, c in enumerate(chunks) if MARKER in c])

# C. Is it in the store?
# Chroma:
import chromadb
col = chromadb.PersistentClient("./chroma_db").get_collection("policy")
print("C store count:", col.count())
got = col.get(include=["documents"])
print("C poison stored:", any(MARKER in d for d in got["documents"]))
# numpy+JSON: load vectors.json and run the same `any(MARKER in ...)`

# D. Is it in top-k?
# call your chunk 5 retrieval function directly, NOT the bot
for c in retrieve("What is the refund window for electronics?", k=5):
    print("D hit:", MARKER in str(c), str(c)[:80])
