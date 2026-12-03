"""Build a local ChromaDB knowledge base from the AWS Well-Architected Framework PDF.

Run it once:
    python 05_rag/build_knowledge_base.py
"""

import os
import unicodedata
import urllib.request

from knowledge import DB_PATH, PDF_FILE, embed_passages, open_collection
from pypdf import PdfReader

PDF_URL = "https://docs.aws.amazon.com/pdfs/wellarchitected/latest/framework/wellarchitected-framework.pdf"
CHUNK_SIZE = 1000    # characters per passage
CHUNK_OVERLAP = 200  # shared between neighbouring passages, so a sentence cut in two is still findable
PAGE_HEADER = "AWS Well-Architected Framework Framework "  # printed at the top of every page


def split_into_passages(text: str) -> list[str]:
    """Cut text into overlapping passages, breaking on spaces rather than mid-word."""
    passages = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            cut = text.rfind(" ", start + CHUNK_SIZE // 2, end)
            if cut != -1:
                end = cut
        passages.append(text[start:end].strip())
        if end == len(text):
            break
        start = end - CHUNK_OVERLAP
    return [p for p in passages if len(p) > 50]


def build() -> None:
    if not os.path.exists(PDF_FILE):
        print(f"Downloading {PDF_URL}")
        urllib.request.urlretrieve(PDF_URL, PDF_FILE)

    # 1. Read the PDF page by page and cut each page into passages. Every passage keeps its page number.
    reader = PdfReader(PDF_FILE)
    ids, passages, pages = [], [], []
    for page_number, page in enumerate(reader.pages, start=1):
        text = " ".join((page.extract_text() or "").split())
        # The PDF stores "fi" and "ffi" as single special characters. NFKC turns them back into plain letters.
        text = unicodedata.normalize("NFKC", text).removeprefix(PAGE_HEADER)
        for i, passage in enumerate(split_into_passages(text)):
            ids.append(f"page_{page_number}_{i}")
            passages.append(passage)
            pages.append({"page": page_number})
    print(f"{len(reader.pages)} pages, {len(passages)} passages")

    # 2. Turn the passages into vectors, 96 per call to Bedrock, and 3. store text, page and vector.
    collection = open_collection(create=True)
    batch = 96
    for i in range(0, len(passages), batch):
        part = slice(i, i + batch)
        vectors = embed_passages(passages[part])
        collection.add(ids=ids[part], documents=passages[part], metadatas=pages[part], embeddings=vectors)
        print(f"  embedded {min(i + batch, len(passages))} of {len(passages)}")

    print(f"Done: {collection.count()} passages in {DB_PATH}")


if __name__ == "__main__":
    build()
