from knowledge import embed_question, open_collection

# No agent and no language model here. Just the search.
question = "database in a single Availability Zone"

vector = embed_question(question)
print(f"The question as a vector: {len(vector)} numbers, starting with {[round(x, 3) for x in vector[:4]]}\n")

results = open_collection().query(query_embeddings=[vector], n_results=3)
for passage, meta, distance in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
    print(f"Page {meta['page']}  (distance {distance:.2f}, smaller is closer)")
    print(passage[:300] + "...\n")
