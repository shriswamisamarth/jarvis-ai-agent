# Jarvis AI Agent

A modular, **zero-cost** personal AI agent core — prototyped in the open.
Jarvis-style in ambition (plan → use tools → remember → act), deliberately
small and readable in implementation.

> Status: working prototype. The offline demo runs with **no API key and
> no network**. It is not a shipped product and makes no claims about
> users or adoption.

## Why

Most agent demos quietly assume a paid model and an open wallet. This one
starts from the opposite constraint: **$0 running cost**. A safety guard
blocks paid model names before any call can happen, the planner works
offline by default, and every capability is a small, testable module.

## Architecture

```mermaid
flowchart TD
    U[User task] --> A[Agent core]
    A --> P[Planner<br/>task → steps]
    P --> T[Tool registry<br/>calculator · clock · echo · notes]
    A --> M[(JSON memory<br/>remember / recall)]
    A --> G{Zero-cost guard<br/>paid model?}
    G -->|blocked| X[Refuse to run]
    G -->|free / offline| R[Result + step trace]
    T --> R
    M --> R
```

| Module | Job |
|---|---|
| `jarvis/planner.py` | Turns a task string into an ordered list of steps |
| `jarvis/tools.py` | Tool registry + built-in tools (safe calculator, UTC clock, echo) |
| `jarvis/memory.py` | Persistent key/value memory stored as JSON |
| `jarvis/guard.py` | $0 safety guard: rejects paid model names, enforces zero budget |
| `jarvis/agent.py` | Wires planner, tools, memory, and guard together |
| `jarvis/cli.py` | Command-line interface (`demo`, `ask`, `remember`, `recall`) |

## Quick start (offline, no key)

```bash
git clone https://github.com/<GITHUB_USERNAME>/jarvis-ai-agent.git
cd jarvis-ai-agent

python3 -m jarvis demo
python3 -m jarvis ask "calculate 12 * (3 + 4)"
python3 -m jarvis ask "what time is it"
python3 -m jarvis remember goal "build a zero-cost Jarvis"
python3 -m jarvis recall goal
```

Example demo output:

```text
Jarvis offline demo (no API key, $0)
------------------------------------
Task: calculate 12 * (3 + 4)
  step 1: tool=calculator -> 84
Task: remember project = zero-cost Jarvis
  step 1: memory.remember -> saved 'project'
Task: recall project
  step 1: memory.recall -> zero-cost Jarvis
```

## The zero-cost guard

```python
from jarvis.guard import assert_free_model

assert_free_model("gemini-3.5-flash-lite")   # free tier: allowed
assert_free_model("some-model-pro")          # raises ZeroCostViolation
```

Model names containing paid-tier markers (`pro`, `ultra`, `premium`,
`paid`, …) are rejected, and the configured budget must stay at exactly
`0`. The guard runs before any tool or model call.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- [ ] Free-tier LLM planner behind the same guard (offline planner stays
      the default)
- [ ] Browser tool (see the companion zero-cost browser agent)
- [ ] Voice in/out
- [ ] Scheduled routines with the same $0 caps

## License

MIT — see [LICENSE](LICENSE).
