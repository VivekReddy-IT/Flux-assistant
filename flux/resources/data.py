"""
Data resources — expose static content or dynamic data via MCP resources.
"""


def register(mcp):

    @mcp.resource("flux://info")
    def server_info() -> str:
        """Returns basic info about this MCP server."""
        return (
            "Flux MCP Server\n"
            "Capabilities: World news fetching, daily planning, system stats.\n"
            "Built with FastMCP."
        )
