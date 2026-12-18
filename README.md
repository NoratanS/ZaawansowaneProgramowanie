# Advanced Programming: assignments

Each assignment lives on its own branch. `main` holds only the shared setup
(uv, Black, pycodestyle, CI).

## What's where

| Topic | Branch |
| --- | --- |
| Python basics | [`python_basic`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_basic) |
| Operators and typing | [`python_typing`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_typing) |
| OOP | [`python_oop`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_oop) |
| Modularization and imports | [`python_modularization`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_modularization) |
| Unit tests | [`unit_tests`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/unit_tests) |
| Queues on files | [`queues_on_files`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/queues_on_files) |
| Queues on SQLite | [`queues_on_sqlite`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/queues_on_sqlite) |
| Queues on RabbitMQ | [`queues_on_rabbit`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/queues_on_rabbit) |
| API + RabbitMQ queueing | [`api_rabbit`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/api_rabbit) |
| API intro (FastAPI) | [`python_api`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_api) |
| API with SQLite and SQLAlchemy | [`python_api_sqlite`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_api_sqlite) |
| CRUD endpoints + integration tests | [`python_api_crud`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_api_crud) |
| JWT authentication and authorization | [`python_api_jwt`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/python_api_jwt) |
| **Project: 2 microservices + RabbitMQ (People Counter)** | [`project`](https://github.com/NoratanS/ZaawansowaneProgramowanie/tree/project) |

The project branch has its own README with a start-up tutorial and an
architecture overview.

### Tasks without their own branch

- **Git basics** (clone, branch, commit, push, merge conflict, rebase squash):
  practice exercise on throwaway `test` / `test_2` branches, which are not kept
  in this repo. The whole repo's history (feature branches, PRs, merges) uses
  the same commands.
- **PEP 8 + CI**: Black and pycodestyle run as a pre-commit hook and in the
  GitHub Actions lint workflow (`.github/workflows/ci.yml`). It is set up on
  `main` and merged into every assignment branch, as the brief asks.
- **IDE / virtual environment setup** (PyCharm, VS Code): covered by `uv sync`,
  which creates the `.venv`. See Setup below.
- **Matrix arithmetic optimisation**: the brief has a heading only, no task.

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
