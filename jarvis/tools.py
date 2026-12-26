"""Tool registry and built-in offline tools."""

import ast
import operator
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable


@dataclass
class Tool:
    name: str
    description: str
    func: Callable[[str], str]


class ToolRegistry:
    """Register tools by name and call them with a single string arg."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, name: str, description: str, func: Callable[[str], str]) -> Tool:
        tool = Tool(name=name, description=description, func=func)
        self._tools[name] = tool
        return tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name!r}")
        return self._tools[name]

    def names(self) -> list[str]:
        return sorted(self._tools)

    def call(self, name: str, arg: str = "") -> str:
        return self.get(name).func(arg)


# --- Built-in tools -------------------------------------------------------

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        return _BIN_OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("Only numbers and + - * / // % ** ( ) are allowed.")


def calculator(expression: str) -> str:
    """Safely evaluate an arithmetic expression (no eval, AST only)."""
    tree = ast.parse(expression, mode="eval")
    result = _eval_node(tree)
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return str(result)


def clock(_arg: str = "") -> str:
    """Current UTC time, ISO-8601."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def echo(text: str) -> str:
    return text


def default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register("calculator", "Evaluate an arithmetic expression", calculator)
    registry.register("clock", "Current UTC time", clock)
    registry.register("echo", "Repeat text back", echo)
    return registry
