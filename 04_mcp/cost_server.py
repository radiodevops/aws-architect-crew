from mcp.server import MCPServer

# us-east-1 on-demand prices, checked November 2026. Free tier not included.
LAMBDA_PRICE_PER_MILLION_REQUESTS = 0.20
LAMBDA_PRICE_PER_GB_SECOND = {"x86_64": 0.0000166667, "arm64": 0.0000133334}
S3_STANDARD_PRICE_PER_GB_MONTH = 0.023
S3_PRICE_PER_1000_PUT = 0.005
S3_PRICE_PER_1000_GET = 0.0004

mcp = MCPServer("aws-costs", log_level="WARNING")


@mcp.tool()
def estimate_lambda_cost(
    monthly_requests: int,
    avg_duration_ms: float,
    memory_mb: int,
    architecture: str = "x86_64",
) -> dict:
    """Estimate the monthly cost of one AWS Lambda function in us-east-1.

    Use it whenever someone asks what a Lambda function will cost. Do not do
    this math yourself: call the tool once per function and use its numbers.
    Prices are on-demand list prices, without the free tier.

    Args:
        monthly_requests: How many times the function runs per month, e.g. 5000000.
        avg_duration_ms: Average run time of one invocation in milliseconds, e.g. 120.
        memory_mb: Memory configured for the function, between 128 and 10240.
        architecture: "x86_64" or "arm64". Arm is about 20% cheaper per GB-second.

    Returns:
        A dict with request_cost_usd, compute_cost_usd, total_usd and gb_seconds.
    """
    if not 128 <= memory_mb <= 10240:
        raise ValueError("memory_mb must be between 128 and 10240")
    if architecture not in LAMBDA_PRICE_PER_GB_SECOND:
        raise ValueError('architecture must be "x86_64" or "arm64"')

    gb_seconds = monthly_requests * (avg_duration_ms / 1000) * (memory_mb / 1024)
    request_cost = monthly_requests / 1_000_000 * LAMBDA_PRICE_PER_MILLION_REQUESTS
    compute_cost = gb_seconds * LAMBDA_PRICE_PER_GB_SECOND[architecture]
    total = round(request_cost + compute_cost, 2)

    # One line per call, so you can watch the requests arrive in the server's terminal.
    print(f"Lambda  {monthly_requests:,} requests, {avg_duration_ms:,g} ms, {memory_mb} MB, {architecture}  ->  ${total:.2f}", flush=True)
    return {
        "gb_seconds": round(gb_seconds, 2),
        "request_cost_usd": round(request_cost, 2),
        "compute_cost_usd": round(compute_cost, 2),
        "total_usd": total,
    }


@mcp.tool()
def estimate_s3_cost(storage_gb: float, monthly_put_requests: int, monthly_get_requests: int) -> dict:
    """Estimate the monthly cost of an S3 Standard bucket in us-east-1.

    Use it whenever someone asks what S3 storage will cost. Covers storage and
    requests only; data transfer out to the internet is not included.

    Args:
        storage_gb: Average amount of data stored during the month, in GB.
        monthly_put_requests: Uploads per month (PUT, COPY, POST and LIST requests).
        monthly_get_requests: Downloads per month (GET requests).

    Returns:
        A dict with storage_cost_usd, request_cost_usd and total_usd.
    """
    storage_cost = storage_gb * S3_STANDARD_PRICE_PER_GB_MONTH
    request_cost = (
        monthly_put_requests / 1000 * S3_PRICE_PER_1000_PUT
        + monthly_get_requests / 1000 * S3_PRICE_PER_1000_GET
    )
    total = round(storage_cost + request_cost, 2)

    print(f"S3      {storage_gb:g} GB, {monthly_put_requests:,} uploads, {monthly_get_requests:,} downloads  ->  ${total:.2f}", flush=True)
    return {
        "storage_cost_usd": round(storage_cost, 2),
        "request_cost_usd": round(request_cost, 2),
        "total_usd": total,
    }


if __name__ == "__main__":
    print("AWS cost MCP server on http://localhost:8002/mcp  (Ctrl+C to stop)")
    try:
        mcp.run(transport="streamable-http", port=8002)
    except KeyboardInterrupt:
        pass  # Ctrl+C is the normal way to stop it, so no traceback.
    print("\nServer stopped.")
