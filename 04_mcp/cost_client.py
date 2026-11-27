from pretty import PrettyOutput
from strands import Agent
from strands.tools.mcp import MCPClient

# The same agent as in episode 3, but the calculators are not in this file. They come from the server.
cost_server = MCPClient.load_servers({"aws-costs": {"url": "http://localhost:8002/mcp"}})

cost_agent = Agent(
    tools=cost_server,
    callback_handler=PrettyOutput(),  # tables instead of raw Markdown
    system_prompt="""You are an AWS cost analyst.
Always use your tools for prices and arithmetic, never estimate numbers yourself.
Show a short breakdown per service and a monthly total.""",
)

cost_agent(
    "My API gets 5 million requests a month. Each Lambda call runs for 120 ms with 512 MB of memory. "
    "I also store 200 GB of photos in S3, with 1 million uploads and 10 million downloads a month. "
    "What will this cost per month? And how much would I save by moving the Lambda function to Arm?"
)
