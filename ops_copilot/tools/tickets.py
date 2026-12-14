"""Support tickets through an MCP server (Chapter 17).

If TICKET_MCP_URL is set, the agent talks to the ticketing MCP server over
Streamable HTTP. Otherwise it launches the same server locally over stdio, so
the capstone works on a laptop with no extra setup.
"""

from __future__ import annotations

import sys

from google.adk.tools import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

from ..config import REPO_ROOT, settings


def ticket_tools() -> list[McpToolset]:
    if settings.ticket_mcp_url:
        params = StreamableHTTPConnectionParams(url=settings.ticket_mcp_url)
    else:
        params = StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable,
                args=[str(REPO_ROOT / "mcp_servers" / "ticketing_server.py")],
            ),
            timeout=10,
        )
    return [McpToolset(connection_params=params, tool_filter=["create_ticket", "get_ticket"])]
