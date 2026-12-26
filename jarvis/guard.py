"""Zero-cost safety guard.

The agent must never call a paid model or spend money. This guard runs
before any tool or model call and refuses to proceed if the configured
model looks like a paid tier or the budget is anything above zero.
"""

# Substrings that mark a model name as a paid tier. Conservative on
# purpose: a false block is cheap, a surprise bill is not.
PAID_MARKERS = ("pro", "ultra", "premium", "paid", "enterprise", "max")


class ZeroCostViolation(RuntimeError):
    """Raised when a configuration could spend money."""


def assert_free_model(model_name: str) -> str:
    """Return the model name if it looks free-tier, else raise."""
    name = (model_name or "").strip().lower()
    if not name:
        raise ZeroCostViolation("No model configured; refusing to guess.")
    for marker in PAID_MARKERS:
        if marker in name:
            raise ZeroCostViolation(
                f"Model {model_name!r} contains paid-tier marker "
                f"{marker!r}; blocked by the $0 rule."
            )
    return model_name


def assert_zero_budget(budget_usd: float) -> float:
    """The only acceptable budget is exactly zero."""
    if budget_usd != 0:
        raise ZeroCostViolation(
            f"Budget must be exactly 0, got {budget_usd!r}."
        )
    return budget_usd
