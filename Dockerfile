# Use uv's Python base image
FROM ghcr.io/astral-sh/uv:python3.13-trixie

WORKDIR /app

# Copy pyproject.toml
COPY pyproject.toml ./

# Install dependencies without building the project
RUN uv pip install --system -r pyproject.toml

# Copy agent file
COPY agent.py ./

# Expose port
EXPOSE 8080

# Run application
CMD ["python", "agent.py"]
