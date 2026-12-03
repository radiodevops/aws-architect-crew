from knowledge import embed_question, open_collection
from pretty import PrettyOutput
from strands import Agent, tool

collection = open_collection()


@tool
def search_well_architected(query: str) -> str:
    """Search the AWS Well-Architected Framework for guidance on a topic.

    Use it for any question about AWS best practices: reliability, security,
    cost optimization, performance, operational excellence or sustainability.
    It runs a semantic search over the official Well-Architected Framework PDF
    and returns the three closest passages, each with its page number.

    Args:
        query: The topic in plain English, e.g. "single availability zone database"
            or "how to protect data at rest".

    Returns:
        Three passages, each starting with its page reference, separated by blank lines.
    """
    results = collection.query(query_embeddings=[embed_question(query)], n_results=3)
    pages = [meta["page"] for meta in results["metadatas"][0]]
    print(f'  searched "{query}"  ->  pages {pages}')
    return "\n\n".join(f"[Page {page}] {passage}" for page, passage in zip(pages, results["documents"][0]))


reviewer = Agent(
    tools=[search_well_architected],
    callback_handler=PrettyOutput(),
    system_prompt="""You are an AWS Well-Architected reviewer.
Answer only from what search_well_architected returns, and cite the page number for every point.
If the passages don't cover the question, say so and don't answer from memory.""",
)

reviewer("My production database runs in a single Availability Zone. What does the Well-Architected Framework say about that?")

print("\n" + "-" * 60 + "\n")

# A question the framework doesn't answer, although the model knows an answer from memory.
# The honest reply is "it's not in the passages".
reviewer("According to the Well-Architected Framework, what is the maximum size of a Lambda deployment package?")
