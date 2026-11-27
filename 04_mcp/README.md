# Episode 4: Sharing tools with MCP

Video: [VIDEO LINK]

The cost calculators from episode 3 move into their own MCP server, so any agent can use them. The functions and docstrings are the same; only the way they're served changes.

## Run it

You need two terminals, both with the virtual environment active.

Terminal 1, the server. Leave it running:

```bash
python 04_mcp/cost_server.py
```

Terminal 2, the clients, in the order the video uses them:

```bash
python 04_mcp/list_tools.py          # no model: asks the server what it offers
python -u 04_mcp/cost_client.py      # the episode 3 agent, with its tools coming from the server
python -u 04_mcp/arm_advisor.py      # a second agent with a different job, same server
```

Every estimate prints one line in terminal 1, so you can watch the calls arrive.

If a client stops with `MCPClientInitializationError`, the server isn't running.

Expected numbers:

| Script | Result |
| --- | --- |
| `cost_client.py` | Lambda $6.00 on x86, $5.00 on Arm. S3 $13.60. Total $19.60. |
| `arm_advisor.py` | checkout $104.00 to $84.00, thumbnails $60.40 to $48.40, nightly-report $1.20 to $0.96. |

## What's in the code

| Part | What it does |
| --- | --- |
| `MCPServer("aws-costs")` | Creates the MCP server. In mcp 1.x this class was called `FastMCP`. |
| `@mcp.tool()` | Registers a function on the server. Note the parentheses. |
| `mcp.run(transport="streamable-http", port=8002)` | Runs the server as its own process on a URL, so several clients can connect. |
| `MCPClient.load_servers({...})` | Builds the connection from a name and a URL, the same shape as the `mcpServers` config other AI tools use. Passed into `tools=`, Strands opens and closes the connection for you. |
| `pretty.py` | Not about MCP. Prints one line per tool call and renders the agent's Markdown as real tables in the terminal, using `rich`. |

This episode uses version 2 of the `mcp` package. Many examples online still import `FastMCP` and `streamablehttp_client`; both names are gone in version 2.

One difference from episode 3: Strands' `@tool` moved each `Args:` line into its parameter's description. An MCP server sends the whole docstring, `Args:` included, as the tool description. The model still reads all of it.

MCP has two common transports. With stdio, the client starts the server as a child process and it dies with that client. With streamable HTTP, the server runs on its own and any number of clients can share it, which is what episodes 6 and 7 need.

Keep the server running if you're going on to episode 6.

Previous: [Episode 3](../03_custom_tools/) · Next: [Episode 5, RAG with ChromaDB](../05_rag/)
