from pypdf import PdfReader

def load_pdf_text(path: str) -> str:
    reader = PdfReader(path)
    return "\n\n".join(page.extract_text() for page in reader.pages)

if __name__=="__main__":
    print(load_pdf_text("data/policy.pdf"))