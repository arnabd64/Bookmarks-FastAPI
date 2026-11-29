# 📚 Bookmarks-FastAPI

A small **FastAPI sample project** that demonstrates how to collect application logs with **Grafana Alloy** and explore them in **Grafana Loki** using the Grafana LGTM stack.

> ⚠️ **This is a learning showcase, not a production application.** It is meant to demonstrate the logging setup. Do not use it as-is for a production service or with sensitive data.

## ✨ What this project demonstrates

- 🐍 A simple Python application built with FastAPI.
- 📝 Application logs written as JSON to a file.
- 📦 A shared volume used by the app and Grafana Alloy.
- 🔎 Grafana Alloy reading log files and sending them to Loki.
- 📊 Grafana Explore used to search and inspect logs.
- 🐳 The services run together using Compose.

## 🏗️ How it works

```mermaid
flowchart LR
    A[FastAPI app] -->|JSON log file| B[(Shared logs volume)]
    B -->|Read log files| C[Grafana Alloy]
    C -->|Push logs| D[Loki in LGTM]
    D --> E[Grafana Explore]
```

The application writes logs to `/app/logs/log.json`. The same volume is mounted read-only inside Alloy at `/var/log/app`, and Alloy forwards matching files to Loki.

## 🧰 Technology used

- **FastAPI** — the sample web application.
- **Python 3.13** — the application runtime.
- **Docker Compose or Podman Compose** — runs the containers.
- **Grafana Alloy** — reads and forwards the log files.
- **Grafana LGTM** — provides Grafana and Loki, along with other observability components.

## 🚀 Run the showcase

### 1. Get the repository

```bash
git clone https://github.com/arnabd64/Bookmarks-FastAPI.git
cd Bookmarks-FastAPI
```

### 2. Configure Grafana Alloy

The `config.alloy` file must contain a file source and a Loki destination. The following example matches the application's `log.json` file and sends logs to Loki over the Compose network:

```alloy
loki.source.file "app_logs" {
  targets = [
    {
      "__path__" = "/var/log/app/*.json",
      "job"      = "bookmarks-fastapi",
    },
  ]

  forward_to = [loki.write.lgtm.receiver]
}

loki.write "lgtm" {
  endpoint {
    url = "http://lgtm:3100/loki/api/v1/push"
  }
}
```

### 3. Check the Compose configuration

Before starting the stack, make sure the checked-in `compose.yml` is complete:

- Under the `alloy` service, use `networks:` (not `netoworks:`) to attach Alloy to `br-net`.
- Remove the unfinished empty entry under the `lgtm` service's `environment` section, or replace it with a valid environment variable if one is needed.

These settings are required for Compose to start the services and for Alloy to reach Loki by the service name `lgtm`.

### 4. Start the services

With Docker Compose:

```bash
docker compose up -d --build
```

Or, with Podman Compose:

```bash
podman-compose up -d --build
```

### 5. Open the services

Once the containers are running, open:

| Service | URL | Purpose |
| --- | --- | --- |
| 📚 FastAPI app | [http://localhost:8000](http://localhost:8000) | Sample application |
| 📊 Grafana | [http://localhost:3000](http://localhost:3000) | Explore logs in Grafana |
| 🛠️ Alloy UI | [http://localhost:12345](http://localhost:12345) | Inspect Alloy and its components |

The ports are bound to `127.0.0.1`, so these services are intended to be accessed from the local machine.

## 🔍 View logs in Grafana

1. Open Grafana at [http://localhost:3000](http://localhost:3000).
2. Go to **Explore** and select **Loki** as the data source.
3. Run this LogQL query:

   ```logql
   {job="bookmarks-fastapi"}
   ```

4. Send a request to the bookmarks endpoint to generate application activity:

   ```bash
   curl http://localhost:8000/bookmarks/
   ```

You should be able to find the matching log entries in Grafana after Alloy has read and forwarded the file contents.

## 🗂️ Useful files

| File or directory | What it is for |
| --- | --- |
| `main.py` | Creates the FastAPI application and registers middleware and routes. |
| `app/` | Application routes and supporting code. |
| `database/` | Database setup and models. |
| `logger/` | Logging configuration and helpers. |
| `logger/log_config.yml` | Configures JSON logging to `./logs/log.json`. |
| `config.alloy` | Grafana Alloy pipeline configuration. |
| `compose.yml` | Runs the application, LGTM stack, and Alloy. |
| `Dockerfile` | Builds the FastAPI container image. |

## 🧯 Troubleshooting

**No logs appear in Grafana?**

- Check that the app is creating `/app/logs/log.json` inside the app container.
- Make sure the `logs` volume is mounted into Alloy at `/var/log/app`.
- Confirm that the Alloy file pattern is `/var/log/app/*.json`; the application writes `log.json`, not `*.log` files.
- Confirm Alloy sends logs to `http://lgtm:3100/loki/api/v1/push` and that both services share the `br-net` network.
- Check the container output:

  ```bash
  docker compose logs app alloy lgtm
  ```

  For Podman Compose, use the equivalent `podman-compose logs app alloy lgtm` command.

## 🧹 Stop the stack

Stop the containers while keeping the named volumes:

```bash
docker compose down
```

To also delete the volumes and their stored data, run `docker compose down -v`. **This deletes the persisted data for the showcase**, so use it only when that is what you intend.

## 📄 License

This project is available under the [MIT License](LICENSE).
