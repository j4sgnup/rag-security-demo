from dotenv import load_dotenv
from openai import OpenAI
import chromadb

from chunking import get_chunks

load_dotenv()

from config import EMBED_MODEL, DB_PATH, COLLECTION

def embed(texts: list[str]) -> list[list[float]]:
    resp = OpenAI().embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def main():
    chunks = get_chunks()
    vectors = embed(chunks)

    db = chromadb.PersistentClient(path=DB_PATH)
    try:
        db.delete_collection(COLLECTION) 
    except Exception:
        pass
    col = db.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

    col.upsert(
        ids=[f"chunk-{i}" for i in range(len(chunks))],
        documents=chunks,
        embeddings=vectors,
        metadatas=[{"source": "policy.pdf", "chunk_index": i} for i in range(len(chunks))],
    )
    print(f"Stored {len(chunks)} chunks using {EMBED_MODEL}")


if __name__ == "__main__":
    main()

