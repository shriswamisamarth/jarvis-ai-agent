"""Agent core: guard -> plan -> execute tools/memory -> trace."""

from .guard import assert_free_model, assert_zero_budget
from .memory import JsonMemory
from .planner import plan
from .tools import ToolRegistry, default_registry


class Agent:
    def __init__(
        self,
        memory: JsonMemory | None = None,
        registry: ToolRegistry | None = None,
        model: str = "offline",
        budget_usd: float = 0,
    ) -> None:
        # The $0 guard runs first, before anything else can happen.
        assert_zero_budget(budget_usd)
        if model != "offline":
            assert_free_model(model)
        self.model = model
        self.memory = memory or JsonMemory()
        self.registry = registry or default_registry()

    def run(self, task: str) -> dict:
        steps = plan(task)
        trace = []
        for index, step in enumerate(steps, start=1):
            if step.kind == "tool" and step.target == "list-tools":
                result = ", ".join(self.registry.names())
                label = "tool=list-tools"
            elif step.kind == "tool":
                result = self.registry.call(step.target, step.arg)
                label = f"tool={step.target}"
            elif step.kind == "memory":
                action = getattr(self.memory, step.target)
                result = action(step.key, step.arg) if step.target == "remember" else action(step.key)
                label = f"memory.{step.target}"
            else:
                result = step.arg
                label = "respond"
            trace.append({"step": index, "label": label, "result": result})
        return {
            "task": task,
            "steps": trace,
            "answer": trace[-1]["result"] if trace else "",
        }
