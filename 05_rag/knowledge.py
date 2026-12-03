import json
import os

import boto3
import chromadb
from botocore.config import Config

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_FILE = os.path.join(HERE, "wellarchitected-framework.pdf")
DB_PATH = os.path.join(HERE, "knowledge_base")
COLLECTION = "well_architected"
EMBEDDING_MODEL = "amazon.titan-embed-text-v2:0"

# The same region Strands uses for the agent's model. Bedrock limits how many calls you can make per minute;
# "adaptive" makes boto3 slow down and try again when it hits that limit, instead of giving up.
bedrock = boto3.client(
    "bedrock-runtime",
    region_name=boto3.Session().region_name or "us-west-2",
    config=Config(retries={"mode": "adaptive", "max_attempts": 10}),
)


def embed(text: str) -> list[float]:
    """Turn a piece of text into a vector: 1,024 numbers that place it near texts with a similar meaning."""
    response = bedrock.invoke_model(modelId=EMBEDDING_MODEL, body=json.dumps({"inputText": text}))
    return json.loads(response["body"].read())["embedding"]


def open_collection(create: bool = False):
    """Open the local ChromaDB collection. We bring our own vectors, so Chroma gets no embedding function."""
    client = chromadb.PersistentClient(path=DB_PATH)
    if create:
        if COLLECTION in [c.name for c in client.list_collections()]:
            client.delete_collection(COLLECTION)
        return client.create_collection(COLLECTION, embedding_function=None)
    return client.get_collection(COLLECTION, embedding_function=None)
