import asyncio
import sys

from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.types import TextContent

from broker.security import evaluate_request
from audit.logger import write_audit_log


# MCP Server location
SERVER_FILE = Path(__file__).parent / "mcp_server" / "server.py"


# Map actions to MCP tools
TOOL_MAP = {
    "read_financial_records": {
        "tool": "read_financial_records",
        "resource": "financial_records",
        "action": "read"
    },

    "read_salary_records": {
        "tool": "read_salary_records",
        "resource": "salary_records",
        "action": "read"
    },

    "delete_cloud_resource": {
        "tool": "delete_cloud_resource",
        "resource": "cloud_resources",
        "action": "delete_resource"
    }
}


async def run_broker(client, agent, tool_name, arguments=None):

    if arguments is None:
        arguments = {}

    if tool_name not in TOOL_MAP:
        print("BLOCK: Unknown tool requested.")
        return

    tool_info = TOOL_MAP[tool_name]

    # Create security request
    request = {
        "agent": agent,
        "action": tool_info["action"],
        "resource": tool_info["resource"],
        "content": str(arguments)
    }

    print("\n-----------------------------------")
    print("AGENT:", agent)
    print("REQUESTED TOOL:", tool_name)

    # SECURITY BROKER CHECK
    decision = evaluate_request(request)

    print("\nSECURITY DECISION:", decision["decision"])
    print("REASON:", decision["reason"])

    # Record security decision
    write_audit_log({
        "agent": agent,
        "tool": tool_name,
        "decision": decision["decision"],
        "reason": decision["reason"]
    })

    # Only allow approved requests to reach MCP Server
    if decision["decision"] not in [
        "ALLOW",
        "ALLOW WITH MONITORING"
    ]:

        print("\nTOOL EXECUTION: DENIED")
        return

    # Forward approved request to MCP Server
    print("\nTOOL EXECUTION: FORWARDED TO MCP SERVER")

    result = await client.call_tool(tool_name, arguments)

    if result.is_error:
        print("MCP TOOL ERROR")
        return

    print("\nMCP SERVER RESPONSE:")

    for item in result.content:
        if isinstance(item, TextContent):
            print(item.text)

    print("-----------------------------------")


async def main():

    # Start MCP Server as a subprocess
    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_FILE)]
    )

    # Connect MCP Client to MCP Server
    async with Client(server_parameters) as client:

        print("\nCONNECTED TO MCP SERVER")
        print("SERVER:", client.server_info.name)

        # Test 1: Finance AI
        await run_broker(
            client,
            "Finance AI",
            "read_financial_records"
        )

        # Test 2: Unauthorized access
        await run_broker(
            client,
            "Customer Support AI",
            "read_salary_records"
        )

        # Test 3: High-risk operation
        await run_broker(
            client,
            "Cloud AI",
            "delete_cloud_resource",
            {"resource_id": "CLOUD-101"}
        )


if __name__ == "__main__":
    asyncio.run(main())