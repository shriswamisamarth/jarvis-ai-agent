"""Offline rule-based planner: task string -> ordered steps.

Deliberately deterministic and dependency-free so the agent core can be
tested and demoed with no API key. A free-tier LLM planner can later
produce the same Step objects behind the zero-cost guard.
"""

import re
from dataclasses import dataclass


@dataclass
class Step:
    kind: str          # "tool", "memory", or "respond"
    target: str        # tool name, memory action, or "" for respond
    arg: str = ""
    key: str = ""      # memory key, when kind == "memory"


_ARITHMETIC = re.compile(r"^[\d\s\.\+\-\*/%\(\)]+$")


def _plan_one(task: str) -> Step:
    text = task.strip()
    lower = text.lower()

    match = re.match(r"remember\s+(\S+)\s*=\s*(.+)$", text, re.IGNORECASE)
    if match:
        return Step("memory", "remember", arg=match.group(2).strip(), key=match.group(1))
    match = re.match(r"remember\s+(\S+)\s+(.+)$", text, re.IGNORECASE)
    if match:
        return Step("memory", "remember", arg=match.group(2).strip(), key=match.group(1))
    match = re.match(r"(?:recall|forget)\s+(\S+)$", text, re.IGNORECASE)
    if match:
        action = "recall" if lower.startswith("recall") else "forget"
        return Step("memory", action, key=match.group(1))

    match = re.match(r"(?:calculate|calc|compute)\s+(.+)$", text, re.IGNORECASE)
    if match:
        return Step("tool", "calculator", arg=match.group(1).strip())
    if _ARITHMETIC.match(text) and any(ch.isdigit() for ch in text):
        return Step("tool", "calculator", arg=text)

    if lower in ("time", "clock", "date") or "what time" in lower:
        return Step("tool", "clock")
    if lower in ("tools", "list tools"):
        return Step("tool", "list-tools")
    match = re.match(r"echo\s+(.+)$", text, re.IGNORECASE)
    if match:
        return Step("tool", "echo", arg=match.group(1))

    return Step(
        "respond",
        "",
        arg=(
            "Offline planner: I can calculate, tell the time, echo, and "
            "remember/recall notes. Try 'calculate 12 * (3 + 4)' or "
            "'remember goal = build Jarvis'."
        ),
    )


def plan(task: str) -> list[Step]:
    """Split compound tasks on ' then ' / ';' into ordered steps."""
    parts = [p.strip() for p in re.split(r"\s+then\s+|;", task) if p.strip()]
    if not parts:
        return [Step("respond", "", arg="Give me a task to plan.")]
    return [_plan_one(part) for part in parts]
