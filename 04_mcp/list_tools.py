from strands.tools.mcp import MCPClient

# No model here. Just ask the server what it offers.
[cost_server] = MCPClient.load_servers({"aws-costs": {"url": "http://localhost:8002/mcp"}})

with cost_server:
    for tool in cost_server.list_tools_sync():
        print(tool.tool_name)
        print(tool.tool_spec["description"])
        print()
