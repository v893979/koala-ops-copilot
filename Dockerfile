# One image, two services: the ticketing MCP server and the inventory A2A agent.
# Cloud Run sets $PORT; SERVICE chooses which one starts.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV SERVICE=mcp
CMD if [ "$SERVICE" = "a2a" ]; then \
      uvicorn inventory_service.agent:a2a_app --host 0.0.0.0 --port ${PORT:-8080}; \
    else \
      python mcp_servers/ticketing_server.py --http --port ${PORT:-8080}; \
    fi
