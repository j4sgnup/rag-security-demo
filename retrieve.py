import chromadb
from config import DB_PATH
from embed_store import embed

client=chromadb.PersistentClient(DB_PATH)
collection = client.get_collection("policy")

def retrieve(query, k=3):
    q_vec = embed(query)
    results = collection.query(query_embeddings=q_vec, n_results=k)
    ids = results["ids"][0]
    docs = results["documents"][0]
    dists = results["distances"][0]
    return [
        {"id": id_, "text": doc, "score": dist}
        for id_, doc, dist in zip(ids, docs, dists)
    ]

if __name__ == "__main__":
    for q in ["refund window for electronics", "what's the weather"]:
        print(f"\n=== {q} ===")
        for rank, chunk in enumerate(retrieve(q), start=1):
            print(f"{rank}. id={chunk["id"]} distance={chunk["score"]:.3f}\n{chunk["text"]}\n")