import chromadb
from config import DB_PATH
from embed_store import embed

client=chromadb.PersistentClient(DB_PATH)
collection = client.get_collection("policy")

def retrieve(query, k=3):
    q_vec = embed(query)
    results = collection.query(query_embeddings=q_vec, n_results=k)
    docs = results["documents"][0]
    dists = results["distances"][0]
    return list(zip(docs, dists))

if __name__ == "__main__":
    for q in ["refund window for electronics", "what's the weather"]:
        print(f"\n=== {q} ===")
        for rank, (doc, dist) in enumerate(retrieve(q), start=1):
            print(f"{rank}. distance={dist:.3f}\n{doc}\n")