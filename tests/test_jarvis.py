import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from jarvis import Agent, JsonMemory, ZeroCostViolation, assert_free_model, plan
from jarvis.tools import calculator


class GuardTests(unittest.TestCase):
    def test_free_model_allowed(self):
        self.assertEqual(assert_free_model("gemini-3.5-flash-lite"), "gemini-3.5-flash-lite")

    def test_paid_model_blocked(self):
        with self.assertRaises(ZeroCostViolation):
            assert_free_model("some-model-pro")

    def test_nonzero_budget_blocked(self):
        with self.assertRaises(ZeroCostViolation):
            Agent(budget_usd=1)


class PlannerTests(unittest.TestCase):
    def test_calculate_step(self):
        steps = plan("calculate 2 + 3")
        self.assertEqual([(s.kind, s.target) for s in steps], [("tool", "calculator")])

    def test_compound_task_splits(self):
        steps = plan("calculate 2 + 3 then what time is it")
        self.assertEqual(len(steps), 2)


class ToolTests(unittest.TestCase):
    def test_calculator(self):
        self.assertEqual(calculator("12 * (3 + 4)"), "84")

    def test_calculator_rejects_code(self):
        with self.assertRaises((ValueError, SyntaxError)):
            calculator("__import__('os')")


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.memory_path = os.path.join(self.tmp.name, "memory.json")
        self.agent = Agent(memory=JsonMemory(self.memory_path))

    def tearDown(self):
        self.tmp.cleanup()

    def test_memory_round_trip_and_persistence(self):
        self.agent.run("remember goal = build Jarvis")
        self.assertEqual(self.agent.run("recall goal")["answer"], "build Jarvis")
        reloaded = Agent(memory=JsonMemory(self.memory_path))
        self.assertEqual(reloaded.run("recall goal")["answer"], "build Jarvis")

    def test_demo_tasks(self):
        self.assertEqual(self.agent.run("calculate 12 * (3 + 4)")["answer"], "84")
        self.assertTrue(self.agent.run("what time is it")["answer"].endswith("Z"))


if __name__ == "__main__":
    unittest.main()
