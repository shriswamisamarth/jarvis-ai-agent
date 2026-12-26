"""Jarvis AI Agent: a zero-cost, modular personal agent core (prototype)."""

from .agent import Agent
from .guard import ZeroCostViolation, assert_free_model, assert_zero_budget
from .memory import JsonMemory
from .planner import Step, plan
from .tools import ToolRegistry, default_registry

__all__ = [
    "Agent",
    "JsonMemory",
    "Step",
    "ToolRegistry",
    "ZeroCostViolation",
    "assert_free_model",
    "assert_zero_budget",
    "default_registry",
    "plan",
]

__version__ = "0.1.0"
