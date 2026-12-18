# People Counter

Two microservices that count the people in a photo and store the results,
connected through RabbitMQ. Domain terms are defined in [GLOSSARY.md](GLOSSARY.md).

## Start the app

You need Docker (with Compose) and [uv](https://docs.astral.sh/uv/).

1. Create your local config:

   ```bash
   cp .env.example .env
   ```

2. Generate the JWT key pair (written into `.env`):

   ```bash
   uv run generate-keys
   ```

3. Build and start the whole stack:

   ```bash
   docker compose up --build
   ```

   The first build downloads the YOLOX model into the image, so it takes a few
   minutes. Later starts take seconds.

4. In a second terminal, mint a client token:

   ```bash
   docker compose exec courier issue-token --sub demo
   ```

5. Open <http://localhost:8001>, paste the token, and submit an image URL or
   upload photos. `/batch` takes several photos at once.

Or use the API directly:

```bash
curl -X POST http://localhost:8000/analyses \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://example.com/people.jpg"}'
# → 202 {"job_id": "...", "result_url": "http://localhost:8001/results/<job_id>"}

curl http://localhost:8001/results/<job_id>
```

| URL | What |
| --- | --- |
| <http://localhost:8000/docs> | Analysis Service API (Swagger) |
| <http://localhost:8001> | Results Service UI |
| <http://localhost:8001/docs> | Results Service API (Swagger) |
| <http://localhost:15672> | RabbitMQ management (user/pass from `.env`) |

Scale the Workers: `docker compose up --scale worker=4`.
Stop everything: `docker compose down` (add `-v` to also delete the data).

## Architecture

```text
              POST /analyses (URL)
 client ───── POST /uploads (files) ──▶ analysis-api ──▶ s3 (uploaded photos)
   │                                        │
   │                                        ▼
   │                                  [analysis-jobs]   RabbitMQ queue
   │                                        │
   │                                        ▼
   │                                    worker ×N       downloads the image,
   │                                        │           counts people (YOLOX)
   │                                        ▼
   │                                 [analysis-results] RabbitMQ queue
   │                                        │
   │                                        ▼
   │                                     courier ── PUT /results/{id} ──▶ results ──▶ postgres
   │                                                                        │
   └──────────────────── GET /results/{id}, UI ─────────────────────────────┘
```

- **Analysis Service** (`services/analysis`, "Service B"): one image with three
  processes, each in its own folder with a `main.py`:
  - `api/`: accepts an Analysis Request or Upload, queues an Analysis Job and
    answers `202` with the job id at once. It never runs the model.
  - `worker/`: consumes jobs, fetches the image (with an SSRF guard), runs YOLOX
    and publishes an Analysis Result. Scaled with `replicas`.
  - `courier/`: consumes results and delivers them to the Results Service.
- **Results Service** (`services/results`, "Service A"): stores results in
  Postgres (first write wins, so a redelivered result is harmless) and serves
  them plus the web UI.

Design points:

- **Resilient Delivery.** Both queues are quorum queues with manual ack. When
  the Results Service is down, the Courier rejects the message and RabbitMQ
  redelivers it after a delay (2–60 s) up to 20 times, then moves it to
  `analysis-results.dlq`. Nothing is lost while Service A is down.
- **Dead-letter queues.** A job that keeps failing ends up in
  `analysis-jobs.dlq` instead of looping forever.
- **JWT auth with one key pair.** Clients call the Analysis Service with a token
  minted by `issue-token`. The Courier signs its own token to write to the
  Results Service. Both services verify with the public key only.
- **No shared code between services.** The result format is checked from both
  sides by the contract tests in `tests/contract`. See
  [ADR 0001](docs/adr/0001-no-shared-contracts-package.md).

## Development setup

```bash
uv sync
uv run pre-commit install
```

`uv sync` installs the project and dev tools. `pre-commit install` turns on
the git hook that checks your code on every commit (run it once per clone).

## Code style

Code is formatted with [Black](https://black.readthedocs
with [pycodestyle](https://pycodestyle.pycqa.org/) (line length 88).
The same checks run in CI on every push to `main`/`dev`

Run the checks manually:

```bash
uv run black .               # format code
uv run pycodestyle .         # check style
uv run pre-commit run --all-files   # run all hooks on e
```

## Tests

The repo is a uv workspace with two services in `services/`. Run one test tier
at a time from the repo root:

```bash
uv run pytest -m unit          # pure logic, no I/O
uv run pytest -m integration   # real Postgres + RabbitMQ (needs Docker)
uv run pytest -m e2e           # full compose stack
uv run pytest -m model         # the real YOLOX model on a fixture photo
```

Nothing needs to be started first. Integration tests start throwaway
`postgres:18` and `rabbitmq:4.3-management` containers on random ports and
remove them when the run ends.
