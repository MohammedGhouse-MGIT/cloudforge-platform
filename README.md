# CloudForge

### A real-time cloud platform reference project

**CloudForge** is a small, runnable reference implementation of four cloud-computing building blocks: a platform control plane, an asynchronous workflow engine, replicated object storage, and a live monitoring dashboard. It is designed for learning, local demos, and extension—not as a production cloud service.

> **Stack:** Python 3.12 · FastAPI · asyncio · HTTPX · Docker Compose · HTML/CSS/JavaScript · Canvas

---

## At a glance

| Component | Responsibility | Local endpoint |
|---|---|---|
| CloudForge Platform | Project API, service integration, metrics aggregation | `http://localhost:8000` |
| Workflow Engine | Queue, one async worker, progress and execution state | `http://localhost:8001` |
| Distributed Storage | Object upload/download, SHA-256 metadata, three local copies | `http://localhost:8002` |
| Monitoring Dashboard | Responsive live view and recent activity graph | `http://localhost:8003` |

## Architecture

```mermaid
flowchart LR
    U[Developer / API client] -->|REST| CF[CloudForge Platform<br/>Control plane :8000]
    B[Browser] -->|poll every 2 seconds| UI[Monitoring dashboard :8003]
    UI -->|metrics| CF
    CF -->|submit / list| WF[Workflow engine :8001]
    WF --> Q[Async job queue]
    Q --> W[Worker]
    W --> S1[Validate]
    S1 --> S2[Transform]
    S2 --> S3[Persist]
    CF -->|object API| OS[Storage API :8002]
    OS --> M[In-memory metadata index]
    OS --> N1[(Node 1)]
    OS --> N2[(Node 2)]
    OS --> N3[(Node 3)]
    N1 -. same object bytes .-> N2
    N2 -. same object bytes .-> N3
```

### Workflow lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant Platform
    participant Engine
    participant Queue
    participant Worker
    Client->>Platform: POST /api/workflows
    Platform->>Engine: POST /workflows
    Engine->>Queue: enqueue job (202 Accepted)
    Engine-->>Platform: job ID + queued state
    Platform-->>Client: job ID + queued state
    Queue->>Worker: dequeue
    Worker->>Worker: run steps; update progress
    Client->>Platform: GET /api/workflows
    Platform->>Engine: GET /workflows
    Engine-->>Platform: live state and progress
    Platform-->>Client: workflow list
```

## Dashboard preview

The dashboard is served at port `8003`. Its key panels update every two seconds from the running services:

- **Platform counters:** projects, workflow runs, stored objects, object bytes.
- **Workflow state:** queued, running, succeeded, and failed counts.
- **Storage cluster:** configured nodes and replica-copy count.
- **Recent events:** latest platform submissions, plus a rolling 60-second activity plot.

![Illustrative workflow throughput graph](docs/workflow-throughput.svg)

The graph is an illustrative design-time curve to explain the dashboard visualization. The live dashboard graph uses events produced by your running demo, so it starts empty until workflows are submitted.

## Run locally with Docker Compose

Requirements: Docker Desktop (or Docker Engine) with the Compose plugin.

```bash
docker compose up --build
```

Open `http://localhost:8003` for the dashboard and `http://localhost:8000/docs` for the interactive platform API docs. Each service also exposes `/health`.

In another terminal, generate a project and sample workflow activity:

```bash
python -m pip install -r requirements.txt
python demo.py
```

The workflow engine processes jobs asynchronously. Refresh the dashboard or API to watch jobs progress from `queued` through `running` to `succeeded`.

Stop the services with `Ctrl+C`, then run `docker compose down`. The named `objects` volume retains uploaded object bytes; service workflow/project state is in memory and resets when containers restart.

## API examples

Create a project:

```bash
curl -X POST http://localhost:8000/api/projects \
  -H 'Content-Type: application/json' \
  -d '{"name":"demo","region":"local"}'
```

Submit a workflow:

```bash
curl -X POST http://localhost:8000/api/workflows \
  -H 'Content-Type: application/json' \
  -d '{"name":"hello-pipeline","steps":["validate","transform","persist"]}'
```

Upload and retrieve an object (storage service):

```bash
curl -X POST http://localhost:8002/objects/greeting.txt \
  -F 'file=@README.md'
curl -OJ http://localhost:8002/objects/greeting.txt
```

## Repository layout

```text
cloudforge-project/
├── cloudforge/app.py       # Platform API and metrics aggregation
├── workflow/app.py         # Async queue, worker, job state
├── storage/app.py          # Object API and three local replicas
├── dashboard/app.py        # Live dashboard UI and metrics proxy
├── docs/                   # Architecture and graph assets
├── demo.py                 # Sample project/workflows
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Design and extension notes

- **Workflow processing:** one in-process asyncio worker, FIFO queue, progress and timestamps. Add a durable broker (such as RabbitMQ, NATS, or Kafka), multiple workers, retry/backoff, idempotency, and dead-letter handling before production use.
- **Storage:** writes each object to three directories on one mounted volume and returns a SHA-256 checksum. These directories demonstrate replication logic only; they are not independent machines or failure domains. Metadata is in memory, uploads are read into memory, and there is no consensus, repair loop, authentication, encryption, or quota enforcement.
- **Platform and monitoring:** the API and event history are in-memory, and the dashboard polls rather than using a streaming protocol. For production, add persistent relational metadata, authn/authz, TLS, structured logs, OpenTelemetry, Prometheus-compatible metrics, alerting, rate limits, and health/readiness checks.
- **Deployment:** Compose is for local learning and a single host. A production deployment should use a container orchestrator and externally managed secrets, networking, storage, and observability.

## License

MIT. See [LICENSE](LICENSE).
