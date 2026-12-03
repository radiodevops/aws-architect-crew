import re
import sys

from knowledge import open_collection

# Does the framework contain these exact words? No model here either: a plain text search over the stored passages.
# Usage: python 05_rag/check_quote.py "the words to look for"
words = re.findall(r"[a-z0-9]+", sys.argv[1].lower())
pattern = re.compile(r"[^a-z0-9]+".join(words), re.IGNORECASE)

stored = open_collection().get()
hits = [(meta["page"], pattern.search(passage), passage) for passage, meta in zip(stored["documents"], stored["metadatas"])]
hits = sorted((page, match, passage) for page, match, passage in hits if match)

if not hits:
    print("These words are not in the framework.")
else:
    print(f"Found on page {sorted({page for page, _, _ in hits})}")
    page, match, passage = hits[0]
    print(f"\nPage {page}: ...{passage[max(0, match.start() - 150):match.end() + 150]}...")
