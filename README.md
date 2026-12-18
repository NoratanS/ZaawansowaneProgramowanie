## Setup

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

## Queues on RabbitMQ

The queues_on_files job queue, moved to the RabbitMQ queue `phone_calls`.
A job's status is where its message is:

| Status | In RabbitMQ | Management UI column |
| --- | --- | --- |
| `pending` | queued, waiting for a consumer | Ready |
| `in_progress` | delivered to a consumer, not acknowledged yet | Unacked |
| `done` | acknowledged, so RabbitMQ deletes it | Ack rate |

RabbitMQ hands each job to one consumer only, and each consumer takes one job
at a time (`prefetch_count=1`). A job is acknowledged only after its work
finishes, so if a consumer dies mid-job the job goes back to `pending`.

```bash
cd src/queues_on_rabbit
docker compose up -d                                     # start RabbitMQ
for i in $(seq 100); do uv run python producer.py; done   # queue 100 jobs
uv run python consumer.py    # run this in several terminals
```

Each job takes 30s. Watch the queue at <http://localhost:15672> (guest / guest).
Consumers don't poll: RabbitMQ pushes the next job as soon as one is free.
