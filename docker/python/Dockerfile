FROM python:3.12.12 AS builder
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=true \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_CACHE_DIR=/var/cache/pypoetry \
    POETRY_HOME=/usr/local/pypoetry \
    POETRY_VERSION=2.2.1
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
RUN curl -sSL --connect-timeout 30 https://install.python-poetry.org | python3 -
ENV PATH="${POETRY_HOME}/bin:${PATH}"
RUN command -v poetry && poetry --version
WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-root

FROM python:3.12.12 AS migrations
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:${PATH}"
COPY pyproject.toml alembic.ini ./
COPY /app/schemas/models.py .
COPY migrations/ /app/migrations


FROM python:3.12.12 AS api
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:${PATH}"
COPY app/ .
COPY .env .

FROM python:3.12.12 as handler
WORKDIR /handler
COPY --from=builder /app/.venv /handler/.venv
ENV PATH="/handler/.venv/bin:${PATH}"
COPY task_handler/ .
COPY .env .

FROM python:3.12.12 as tests
WORKDIR /workspace
COPY --from=builder /app/.venv /workspace/.venv
ENV PATH="/workspace/.venv/bin:${PATH}"
COPY tests/ tests/
COPY ./run_tests.sh ./run_tests.sh
COPY app/ app/
COPY task_handler/ task_handler/
COPY pyproject.toml pyproject.toml
RUN test -x /workspace/.venv/bin/python && /workspace/.venv/bin/python -m pip --version
RUN chmod +x /workspace/run_tests.sh
ENV API_BASE_URL="http://python:5000/api"
ENV PYTHONPATH="/workspace/app:/workspace/task_handler:/workspace"
