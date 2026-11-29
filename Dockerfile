# Stage 1: Setup runtime environment
FROM python:3.13-alpine AS builder

COPY requirements.txt .

RUN python3 -m venv .venv && \
    .venv/bin/pip install --no-cache-dir --progress-bar=off -r requirements.txt

# Stage 2: Run the Application
FROM python:3.13-alpine

# Create a non-root user and group
RUN addgroup -S apprunner \
    && adduser -S -G apprunner -h /app -s /sbin/nologin apprunner \
    && mkdir -p /app/logs && chown apprunner:apprunner /app/logs

WORKDIR /app

COPY --from=builder --chown=apprunner:apprunner /.venv/ /.venv/

COPY --chown=apprunner:apprunner . .

ENV PATH="/.venv/bin:$PATH"
ENV UVICORN_HOST=0.0.0.0
ENV UVICORN_PORT=8000
ENV UVICORN_WORKERS=2
ENV UVICORN_ACCESS_LOG=false
ENV UVICORN_LOG_LEVEL=error

# Drop to non-root user
USER apprunner

EXPOSE 8000

CMD ["uvicorn", "main:app"]
