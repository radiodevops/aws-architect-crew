from pretty import PrettyOutput
from strands import Agent
from strands.tools.mcp import MCPClient

# A second agent with a different job. It connects to the same server, and no calculator code is copied.
cost_server = MCPClient.load_servers({"aws-costs": {"url": "http://localhost:8002/mcp"}})

arm_advisor = Agent(
    tools=cost_server,
    callback_handler=PrettyOutput(),  # tables instead of raw Markdown
    system_prompt="""You advise teams on moving AWS Lambda functions from x86 to Arm.
Always use your tools for prices and arithmetic, never estimate numbers yourself.
Answer with one small table and one sentence of advice.""",
)

arm_advisor(
    "We run three Lambda functions: "
    "checkout: 20 million requests a month, 300 ms, 1024 MB. "
    "thumbnails: 2 million requests a month, 900 ms, 2048 MB. "
    "nightly-report: 30 requests a month, 600000 ms, 4096 MB. "
    "How much would each one save per month on Arm, and which should we move first?"
)
