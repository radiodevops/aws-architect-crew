import json
import os

import boto3
import chromadb
from botocore.config import Config

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_FILE = os.path.join(HERE, "wellarchitected-framework.pdf")
DB_PATH = os.path.join(HERE, "knowledge_base")
COLLECTION = "well_architected"
EMBEDDING_MODEL = "global.cohere.embed-v4:0"  # Cohere Embed v4, through a global inference profile

# The same region Strands uses for the agent's model. Bedrock limits how many calls you can make per minute;
# "adaptive" makes boto3 slow down and try again when it hits that limit, instead of giving up.
bedrock = boto3.client(
    "bedrock-runtime",
    region_name=boto3.Session().region_name or "us-west-2",
    config=Config(retries={"mode": "adaptive", "max_attempts": 10}),
)


def _embed(texts: list[str], input_type: str) -> list[list[float]]:
    """Turn texts into vectors: 1,024 numbers each, which place a text near texts with a similar meaning."""
    body = {"texts": texts, "input_type": input_type, "embedding_types": ["float"], "output_dimension": 1024}
    response = bedrock.invoke_model(modelId=EMBEDDING_MODEL, body=json.dumps(body))
    return json.loads(response["body"].read())["embeddings"]["float"]


def embed_passages(passages: list[str]) -> list[list[float]]:
    """Up to 96 passages in one call. The model is told these are documents to be searched."""
    return _embed(passages, "search_document")


def embed_question(question: str) -> list[float]:
    """One question. The model is told this is a search query, so it lands near passages that answer it."""
    return _embed([question], "search_query")[0]


def open_collection(create: bool = False):
    """Open the local ChromaDB collection. We bring our own vectors, so Chroma gets no embedding function."""
    client = chromadb.PersistentClient(path=DB_PATH)
    if create:
        if COLLECTION in [c.name for c in client.list_collections()]:
            client.delete_collection(COLLECTION)
        return client.create_collection(COLLECTION, embedding_function=None, configuration={"hnsw": {"space": "cosine"}})
    return client.get_collection(COLLECTION, embedding_function=None)
