"""
Flux MCP Server — Entry Point
Run with: python flux_server.py
"""

from mcp.server.fastmcp import FastMCP
from flux.tools import register_all_tools
from flux.prompts import register_all_prompts
from flux.resources import register_all_resources
from flux.config import config

# Create the MCP server instance
mcp = FastMCP(
    name=config.SERVER_NAME,
    instructions=config.SERVER_INSTRUCTIONS,
)

# Register tools, prompts, and resources
register_all_tools(mcp)
register_all_prompts(mcp)
register_all_resources(mcp)

def main():
    mcp.run(transport='sse')

if __name__ == "__main__":
    main()