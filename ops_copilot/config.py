"""Central configuration, read once from environment variables.

Every setting has a safe local default so that students can run the agent
with nothing more than a Gemini API key. Switching a backend to a managed
Google Cloud service is a matter of changing one variable.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


@dataclass(frozen=True)
class Settings:
    # The model alias. Pin a specific version in production (see Chapter 9).
    model: str = _env("OPS_MODEL", "gemini-flash-latest")
    # Orders: "csv" (local sample data) or "bigquery".
    orders_backend: str = _env("ORDERS_BACKEND", "csv")
    bq_table: str = _env("BQ_ORDERS_TABLE", "")  # project.dataset.table
    # Policies: "local" (keyword search over data/policies) or "rag_engine".
    policy_backend: str = _env("POLICY_BACKEND", "local")
    rag_corpus: str = _env("RAG_CORPUS", "")  # projects/../ragCorpora/..
    # Business rules enforced in code, never by the prompt alone.
    refund_auto_limit: float = float(_env("REFUND_AUTO_LIMIT", "50"))
    refund_hard_limit: float = float(_env("REFUND_HARD_LIMIT", "200"))
    # Optional integrations. Empty means "not configured".
    ticket_mcp_url: str = _env("TICKET_MCP_URL", "")  # e.g. http://localhost:8081/mcp
    inventory_a2a_url: str = _env("INVENTORY_A2A_URL", "")  # e.g. http://localhost:8001
    model_armor_template: str = _env("MODEL_ARMOR_TEMPLATE", "")


settings = Settings()
