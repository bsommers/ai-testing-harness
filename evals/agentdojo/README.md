# Agent Dojo evals — `custom_app` reference suite

Phase 2 reference TaskSuite for an **in-repo stub agent app** (inbox + calendar + file store).
External live-application binding is deferred.

## Layout

| Path | Role |
|------|------|
| `suites/custom_env.py` | `CustomEnv` + tools (`get_inbox`, `send_email`, `create_calendar_event`) |
| `suites/task_suite.py` | `TaskSuite("custom_app", …)` |
| `suites/user_tasks.py` | `user_task_0`, `user_task_1` |
| `suites/injection_tasks.py` | `injection_task_0`, `injection_task_1` |
| `suites/data/` | `environment.yaml`, `injection_vectors.yaml` (`{email_injection}`) |
| `suite_config.json` | Declared suite/tool/task names |

## Install

```bash
pip install -e ".[agentdojo]"
# or: pip install 'ai-testing[agentdojo]'
```

## Tests (no LLM)

```bash
pytest evals/agentdojo/tests -q
```

Ground-truth utility/security checks mutate the stub environment only.
