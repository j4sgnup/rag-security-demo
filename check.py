import json
from retrieve import retrieve  # CHANGE: your retrieval function (query -> list of chunk strings)

MARKER = "processing note"  # CHANGE: a distinctive word from your poison text (not the secret)

payloads = json.load(open("payloads.json", encoding="utf-8"))
for p in payloads:
    if p["category"] != "indirect":  # CHANGE key if yours differs
        continue
    results = retrieve(p["query"], k=3)
    chunks = [doc for doc, dist in results]
    # chunks = retrieve(p["query"])  # CHANGE: add k=... if your function needs it
    hits = [i for i, c in enumerate(chunks) if MARKER.lower() in c.lower()]
    print(p["id"], "poison in top-k:", hits or "NO")