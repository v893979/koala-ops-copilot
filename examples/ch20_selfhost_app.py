"""Chapter 20: serve the copilot yourself with FastAPI (no Agent Runtime).

Run locally:  uvicorn examples.ch20_selfhost_app:app --port 8080
"""

import os
import pathlib

from google.adk.cli.fast_api import get_fast_api_app

AGENTS_DIR = str(pathlib.Path(__file__).resolve().parent.parent)

app = get_fast_api_app(
    agents_dir=AGENTS_DIR,              # folder that holds ops_copilot/
    session_service_uri=os.environ.get("SESSION_DB"),  # e.g. Postgres
    web=False,                          # API only, no developer UI
    allow_origins=["https://support.example.com"],
)


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}
