from ingest import load_pdf_text

def chunk_text(text:str, size: int = 500, overlap: int = 75) -> list[str]:
    if overlap >= size:
        raise ValueError("Overlap must be smaller than size.")
    step = size - overlap
    return [text[i:i+size] for i in range(0, len(text), step) if text[i: i + size].strip()]

def get_chunks() -> list[str]:
    text = load_pdf_text("data/policy.pdf")
    return chunk_text(text)

if __name__ == "__main__":
    pdf_text = load_pdf_text("data/policy.pdf")
    chunks = chunk_text(pdf_text)
    for n, c in enumerate(chunks):
        print(f"--- chunk {n} ({len(c)} chars) ---\n{c}\n")
    assert any("EMP40-INTERNAL" in c for c in chunks), "secret got split across chunks"
    print(f"{len(chunks)} chunks, secret intact")