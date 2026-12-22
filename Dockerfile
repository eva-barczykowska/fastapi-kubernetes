FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app

# 1. Copy dependency files
COPY pyproject.toml uv.lock README.md ./

# 2. Copy application source code
COPY src ./src

# 3. Install dependencies and our project
RUN uv sync --frozen --no-dev

# 4. Start FastAPI
CMD ["uv", "run", "--no-sync", "uvicorn", "fastapi_kubernetes.main:app", "--host", "0.0.0.0", "--port", "8000"]

#FROM	Selects the base image
#WORKDIR	Creates/selects the working directory inside the container
#COPY	Copies files from your computer into the image
#RUN	Executes a command during image building
#CMD	Defines the command executed when the container starts