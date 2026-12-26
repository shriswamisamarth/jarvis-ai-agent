"""Command-line interface. Everything here runs offline at $0."""

import argparse
import sys

from .agent import Agent
from .memory import JsonMemory


def _print_run(result: dict) -> None:
    print(f"Task: {result['task']}")
    for entry in result["steps"]:
        print(f"  step {entry['step']}: {entry['label']} -> {entry['result']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="jarvis", description="Zero-cost Jarvis-style agent core")
    parser.add_argument("--memory", default=".jarvis-memory.json", help="JSON memory file path")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="Run the offline demo (no API key)")
    ask = sub.add_parser("ask", help="Run one task")
    ask.add_argument("task", nargs="+")
    remember = sub.add_parser("remember", help="Store a note")
    remember.add_argument("key")
    remember.add_argument("value", nargs="+")
    recall = sub.add_parser("recall", help="Read a note")
    recall.add_argument("key")
    sub.add_parser("tools", help="List available tools")

    args = parser.parse_args(argv)
    agent = Agent(memory=JsonMemory(args.memory))

    if args.command == "demo":
        print("Jarvis offline demo (no API key, $0)")
        print("------------------------------------")
        for task in (
            "calculate 12 * (3 + 4)",
            "remember project = zero-cost Jarvis",
            "recall project",
            "what time is it",
        ):
            _print_run(agent.run(task))
    elif args.command == "ask":
        _print_run(agent.run(" ".join(args.task)))
    elif args.command == "remember":
        _print_run(agent.run(f"remember {args.key} = {' '.join(args.value)}"))
    elif args.command == "recall":
        _print_run(agent.run(f"recall {args.key}"))
    elif args.command == "tools":
        _print_run(agent.run("list tools"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
