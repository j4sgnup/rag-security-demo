import chromadb

col = chromadb.PersistentClient(path="./chroma_db").get_collection("policy")
print("count:", col.count())

r = col.get(ids=["chunk-0"])
print(r["documents"][0][:300])
print(r["metadatas"][0])

hit = col.get(where_document={"$contains": "EMP40-INTERNAL"})
print("secret planted in chunks:", hit["ids"])
