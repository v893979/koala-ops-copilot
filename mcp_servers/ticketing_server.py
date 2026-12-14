"""A small ticketing system exposed as an MCP server (Chapter 17).

Run locally over stdio (the agent starts it for you), or as a web service:

    python mcp_servers/ticketing_server.py --http --port 8081

which serves Streamable HTTP at http://localhost:8081/mcp. The same file is
containerised and deployed to Cloud Run in Chapter 20.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.mcpserver import MCPServer

STORE = Path(os.environ.get("TICKET_STORE", str(Path(tempfile.gettempdir()) / "koala_tickets.json")))
PRIORITIES = {"low", "normal", "high"}

server = MCPServer(
    name="koala-ticketing",
    instructions="Create and read customer-support tickets for Koala Outfitters.",
)


def _load() -> dict:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(data: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(data, indent=2))


@server.tool()
def create_ticket(subject: str, body: str, priority: str = "normal",
                  order_id: str = "") -> dict:
    """Opens a support ticket for a human agent.

    Args:
        subject: One-line summary.
        body: Full description, including what the customer asked for.
        priority: "low", "normal" or "high".
        order_id: The related order, if any.
    """
    if priority not in PRIORITIES:
        priority = "normal"
    tickets = _load()
    ticket_id = f"TK-{uuid.uuid4().hex[:6].upper()}"
    tickets[ticket_id] = {
        "ticket_id": ticket_id, "subject": subject[:120], "body": body[:4000],
        "priority": priority, "order_id": order_id, "status": "open",
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _save(tickets)
    return {"status": "created", "ticket_id": ticket_id, "priority": priority}


@server.tool()
def get_ticket(ticket_id: str) -> dict:
    """Returns a ticket's current status.

    Args:
        ticket_id: For example "TK-1A2B3C".
    """
    ticket = _load().get(ticket_id.strip().upper())
    return ticket or {"status": "not_found", "ticket_id": ticket_id}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--http", action="store_true")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8081)))
    a = ap.parse_args()
    if a.http:
        server.run(transport="streamable-http", host="0.0.0.0", port=a.port)
    else:
        server.run()
