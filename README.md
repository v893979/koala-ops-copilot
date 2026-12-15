# Koala Ops Copilot

Companion code for **Building Agentic AI: From First Principles to Production on
Google Cloud** by Vaibhav Rastogi.

Koala Outfitters is a fictional Australian outdoor-gear retailer. The Ops
Copilot is a multi-agent customer-operations assistant built with the Agent
Development Kit (ADK) and Gemini, deployed to Agent Runtime on Gemini Enterprise
Agent Platform and published to Gemini Enterprise.

```
ops_coordinator (root, routes requests)
 ├─ order_agent      lookup_order, list_recent_orders   (CSV or BigQuery)
 ├─ policy_agent     search_policies                    (local or RAG Engine)
 ├─ action_agent     issue_refund (human confirmation), create_return_label,
 │                   create_ticket / get_ticket          (MCP server)
 └─ inventory_agent  remote agent over A2A               (optional)
```

## Quick start (laptop, free tier)

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example ops_copilot/.env      # then add your Gemini API key
python -m pytest -q                   # offline unit tests
adk web                               # open http://localhost:8000, pick ops_copilot
```

Set the session state `user:customer_id` to `C-001` in the ADK web UI (State
tab) before chatting, to play the signed-in customer.

## Chapter map

| Chapter | What you add | Git tag |
|---|---|---|
| 15 | Design, repo layout, sample data | `ch15-design` |
| 16 | Root agent and order agent | `ch16-core-agent` |
| 17 | Policy RAG, actions, ticketing MCP server | `ch17-tools-rag` |
| 18 | Inventory agent over A2A | `ch18-a2a` |
| 19 | Guardrails, eval set, tests | `ch19-evals` |
| 20 | Terraform, Cloud Build, Agent Runtime deploy | `ch20-deploy` |
| 21 | Observability, cost, extensions | `ch21-operate` |

The [`examples/`](examples/) folder holds the short listings from Parts I and II (chapters 3, 5, 7, 8, 14, 20 and 21), with offline tests, and [`lecturer-guide/`](lecturer-guide/) holds model answers.

## Running the optional services

```bash
python mcp_servers/ticketing_server.py --http --port 8081      # MCP over HTTP
uvicorn inventory_service.agent:a2a_app --port 8001            # A2A agent
# then in ops_copilot/.env:
#   TICKET_MCP_URL=http://localhost:8081/mcp
#   INVENTORY_A2A_URL=http://localhost:8001
```

## Evaluate

```bash
adk eval ops_copilot eval/ops_copilot_core.evalset.json --config_file_path eval/test_config.json
```

## Deploy

See Chapter 20. In short: `terraform -chdir=infra/terraform apply -var project_id=...`,
then connect the repo to Cloud Build and push to `main`.

## Licence

Code: Apache 2.0. Product names are trademarks of their owners; Koala
Outfitters and all data here are fictional.
