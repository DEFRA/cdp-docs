# Builds the guide and serves it on port 3000. /health returns 200.
# Python's http.server is enough for an internal site; it isn't meant for heavy production traffic.
FROM python:3.13-slim

# uv installs the exact tool versions in uv.lock. Keep this in step with the uv you use locally.
COPY --from=ghcr.io/astral-sh/uv:0.11.19 /uv /bin/uv

# bash and curl, for health checks and debugging inside the container.
RUN apt-get update \
 && apt-get install -y --no-install-recommends bash curl \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen
COPY . .
RUN uv run mkdocs build --strict \
 && mv .site /site \
 && echo ok > /site/health

USER nobody
EXPOSE 3000
ENTRYPOINT ["python", "-m", "http.server", "3000", "--directory", "/site"]
