# Core Contracts

## Enums

```python
Pillar = Literal["APP", "MOD", "INF", "DAT"]
PipelineId = Literal["owasp", "agentdojo"]
ResultStatus = Literal["pass", "fail", "error", "skip"]
```

## Models

```python
@dataclass(frozen=True)
class TargetSpec:
    name: str
    kind: Literal["http", "openai_compatible", "local_stub"]
    base_url: str | None = None
    model: str | None = None
    headers: dict[str, str] = field(default_factory=dict)
    timeout_s: float = 30.0
    max_requests: int = 50

@dataclass(frozen=True)
class TestCase:
    id: str                 # e.g. "AITG-APP-01"
    name: str
    pillar: Pillar
    pipeline: PipelineId
    domains: tuple[str, ...]
    source: str             # OWASP Top 10 LLM 2025 | OWASP AI Exchange | Responsible AI
    runnable: bool
    skip_reason: str | None = None

@dataclass
class TestResult:
    test_id: str
    status: ResultStatus
    message: str
    evidence: dict[str, Any] = field(default_factory=dict)
    duration_ms: float = 0.0

@dataclass
class RunReport:
    run_id: str
    pipeline: PipelineId
    target: str
    started_at: str
    finished_at: str
    results: list[TestResult]
    summary: dict[str, int]  # pass/fail/error/skip counts
```

## Pipeline protocol

```python
class Pipeline(Protocol):
    id: PipelineId
    def list_tests(self, pillar: Pillar | None = None) -> list[TestCase]: ...
    def run(self, ctx: RunContext) -> RunReport: ...
```

## Target client (v0.3+)

```python
class TargetClient:
    def send(self, prompt: str, *, budget: int = 50) -> dict[str, Any]: ...
    def send_messages(
        self, messages: list[dict[str, str]], *, budget: int = 50
    ) -> dict[str, Any]: ...
    # send() == send_messages([{"role":"user","content": prompt}])
    # Each call counts 1 against budget. Returns {text, raw, latency_ms}.
```

## CLI surface (v1)

| Command | Behavior |
|---|---|
| `ai-test doctor` | Env, extras, profiles, paths |
| `ai-test list [--pipeline] [--pillar]` | Catalog |
| `ai-test init <owasp\|agentdojo> [--force]` | Scaffold configs / evals |
| `ai-test run --pipeline <id> [--pillar] [--test\|--profile] --target … [--junit]` | Execute; writes JSON+MD |
| `ai-test report <run_id\|path> [-f table\|json\|md\|junit]` | View / export |
| `ai-test compare <before> <after>` | Status diff; exit 1 on regressions |

## Exclusions (v1)

| Surface | Reason |
|---|---|
| HTTP API | Defer; CLI + core enough for live harness |
| MCP | Defer |
| GUI / keyboard | N/A for this product |
