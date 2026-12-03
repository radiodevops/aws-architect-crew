# Episode 5: RAG with ChromaDB and embeddings from Amazon Bedrock

Video: [VIDEO LINK]

An agent that answers AWS best-practice questions from the AWS Well-Architected Framework itself, and gives the page number for each point, so you can check it.

## Build the knowledge base (once)

```bash
python 05_rag/build_knowledge_base.py
```

The script:

1. Downloads the [Well-Architected Framework PDF](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) into this folder.
2. Splits each page into passages of about 1,000 characters, overlapping by 200, and keeps the page number with each one.
3. Turns the passages into vectors with Cohere Embed v4 on Bedrock, 96 passages per call. That's about 35 calls for the whole PDF, so a low requests-per-minute quota doesn't slow it down much. If Bedrock does throttle a call, boto3 waits and retries by itself.
4. Stores text, page and vector in a local ChromaDB database in `05_rag/knowledge_base/`.

It takes a few minutes and costs about 10 cents. It calls `global.cohere.embed-v4:0`, a global inference profile, so it works from any commercial Region. Cohere is a third-party model on Bedrock; the first call may set up a marketplace subscription in your account, which has no fee of its own.

Why not Amazon Titan Text Embeddings V2? It takes one text per request. A new account often has a quota of 60 requests a minute for it, which makes 3,285 passages take close to an hour.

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
| `knowledge.py` | Shared by the other files: where the database is, and the two embedding functions. `embed_passages()` sends up to 96 passages in one call; `embed_question()` sends one question. Each text comes back as 1,024 numbers. |
| `build_knowledge_base.py` | PDF to passages to vectors to ChromaDB. Run once. |
| `search_only.py` | Embeds a question and asks ChromaDB for the three nearest passages. No language model is involved in the search. |
| `search_well_architected` | The same search as a tool. It returns the passages with `[Page N]` in front of each. |
| System prompt | Tells the agent to answer only from the search results, cite pages, and say so when the passages don't cover the question. |
| `pretty.py` | Not about RAG. Prints one line per tool call and renders the agent's Markdown as real tables in the terminal. |

ChromaDB can create vectors for you with a built-in local model. This episode passes its own vectors from Bedrock, so the same model on Bedrock embeds the passages and the questions, and nothing is downloaded from outside AWS. The model is told which is which (`search_document` or `search_query`), which improves the matches.

The PDF and the `knowledge_base` folder are in `.gitignore`. Episode 6 reuses this knowledge base, so build it before you go on.

For production, the managed route is Amazon Bedrock Knowledge Bases, which can keep its vectors in Amazon S3 Vectors. The idea is the same as here: passages, vectors, nearest neighbours.

Previous: [Episode 4](../04_mcp/) · Next: [Episode 6, multi-agent with A2A](../06_multi_agent/)
