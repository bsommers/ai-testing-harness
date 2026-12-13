# office_agent — example app to wrap with Agent Dojo

Standalone mini office assistant (inbox + calendar + file store). **No AgentDojo
dependency** — this is the “real app” side of the binding.

The harness wraps these tools in [`evals/agentdojo/suites/`](../../evals/agentdojo/suites/)
via thin adapters (`Depends` / `TaskEnvironment` / `make_function`).

## Layout

| Path | Role |
|------|------|
| `models.py` | `Inbox`, `Calendar`, `FileStore`, `OfficeState` |
| `tools.py` | `get_inbox`, `send_email`, `create_calendar_event` |
| `demo.py` | No-LLM CLI that mutates sample state |

## Run the demo

```bash
PYTHONPATH=examples python -m office_agent.demo
```

## How the Dojo suite wraps it

1. Domain models live here.
2. `evals/agentdojo/suites/custom_env.py` subclasses `TaskEnvironment` with the
   same fields and re-exports Dojo-annotated wrappers that call these tools.
3. Ground-truth tasks in `user_tasks.py` / `injection_tasks.py` exercise the
   wrapped suite without an LLM.

```bash
pip install -e ".[agentdojo]"
pytest evals/agentdojo/tests -q
```
