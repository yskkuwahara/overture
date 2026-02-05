# Use uv's Python base image
FROM ghcr.io/astral-sh/uv:python3.13-trixie

WORKDIR /app

# Copy pyproject.toml
COPY pyproject.toml ./

# Install dependencies without building the project
RUN uv pip install --system -r pyproject.toml

# Expose port
EXPOSE 8080

# Run application (use MCP version)
CMD ["python", "src/agent_with_mcp.py"]
