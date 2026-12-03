# Episode 5: RAG with ChromaDB and Amazon Titan embeddings

Video: [VIDEO LINK]

An agent that answers AWS best-practice questions from the AWS Well-Architected Framework itself, and gives the page number for each point, so you can check it.

## Build the knowledge base (once)

```bash
python 05_rag/build_knowledge_base.py
```

The script:

1. Downloads the [Well-Architected Framework PDF](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) into this folder.
2. Splits each page into passages of about 1,000 characters, overlapping by 200, and keeps the page number with each one.
3. Turns each passage into a vector with Amazon Titan Text Embeddings V2 on Bedrock, four calls at a time. If your account's rate limit is low, the build slows down and retries by itself.
4. Stores text, page and vector in a local ChromaDB database in `05_rag/knowledge_base/`.

It takes a few minutes and costs a few cents. You need access to `amazon.titan-embed-text-v2:0` in your Region; Titan embeddings run in the Region you call them in, with no cross-Region profile.

## Run it

In the order the video uses them:

```bash
python -u 05_rag/no_knowledge.py            # the reviewer with nothing to search
python 05_rag/search_only.py                # no model: just the search, with pages and distances
python -u 05_rag/well_architected_agent.py  # the reviewer with the search tool, two questions
```

Open `05_rag/wellarchitected-framework.pdf` at one of the pages the agent cites to check the quote. The page numbers are PDF pages (page 1 is the cover), not the numbers printed at the bottom of each page.

## What's in the code

| Part | What it does |
|---|---|
| `knowledge.py` | Shared by the other files: where the database is, and `embed()`, which sends one piece of text to Titan and gets 1,024 numbers back. |
| `build_knowledge_base.py` | PDF to passages to vectors to ChromaDB. Run once. |
| `search_only.py` | Embeds a question and asks ChromaDB for the three nearest passages. No language model is involved in the search. |
| `search_well_architected` | The same search as a tool. It returns the passages with `[Page N]` in front of each. |
| System prompt | Tells the agent to answer only from the search results, cite pages, and say so when the passages don't cover the question. |
| `pretty.py` | Not about RAG. Prints one line per tool call and renders the agent's Markdown as real tables in the terminal. |

ChromaDB can create vectors for you with a built-in local model. This episode passes its own vectors from Bedrock, so the same Titan model embeds the passages and the questions, and nothing is downloaded from outside AWS.

The PDF and the `knowledge_base` folder are in `.gitignore`. Episode 6 reuses this knowledge base, so build it before you go on.

For production, the managed route is Amazon Bedrock Knowledge Bases, which can keep its vectors in Amazon S3 Vectors. The idea is the same as here: passages, vectors, nearest neighbours.

Previous: [Episode 4](../04_mcp/) · Next: [Episode 6, multi-agent with A2A](../06_multi_agent/)
