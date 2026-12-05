import re
import sys

from knowledge import open_collection

# usage: python 05_rag/check_quote.py "words to look for"
words = re.findall(r"[a-z0-9]+", sys.argv[1].lower())
pattern = re.compile(r"[^a-z0-9]+".join(words), re.IGNORECASE)

stored = open_collection().get()
hits = [(meta["page"], pattern.search(passage), passage) for passage, meta in zip(stored["documents"], stored["metadatas"])]
hits = sorted([hit for hit in hits if hit[1]], key=lambda hit: hit[0])

if not hits:
    print("These words are not in the framework.")
else:
    print(f"Found on page {sorted({page for page, _, _ in hits})}")
    page, match, passage = hits[0]
    print(f"\nPage {page}: ...{passage[max(0, match.start() - 150):match.end() + 150]}...")
