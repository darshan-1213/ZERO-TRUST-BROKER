from mcp.server import MCPServer

# Create MCP Server
mcp = MCPServer("Acme Enterprise Server")


# Tool 1: Financial Records
@mcp.tool()
def read_financial_records():
    """Read company financial records."""

    return {
        "department": "Finance",
        "revenue": "₹50,00,000",
        "expenses": "₹20,00,000",
        "profit": "₹30,00,000"
    }


# Tool 2: HR Salary Records
@mcp.tool()
def read_salary_records():
    """Read employee salary records."""

    return {
        "employee": "Rahul",
        "salary": "₹80,000",
        "department": "HR"
    }


# Tool 3: Cloud Resource Deletion
@mcp.tool()
def delete_cloud_resource(resource_id: str):
    """Delete a cloud resource (demo only)."""

    return {
        "status": "SUCCESS",
        "message": f"Demo resource {resource_id} deleted."
    }


if __name__ == "__main__":
    mcp.run()