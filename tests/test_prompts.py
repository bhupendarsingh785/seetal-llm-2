"""prompts.py — prompts/ folder loader tests."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import prompts  # noqa: E402


class TestPrompts(unittest.TestCase):
    def test_list(self):
        names = prompts.list_prompts()
        for n in ("system", "planner", "vision-ask", "review"):
            self.assertIn(n, names)

    def test_load_has_version(self):
        for n in prompts.list_prompts():
            d = prompts.load(n)
            self.assertTrue(d["version"] and d["version"] != "?")
            self.assertTrue(d["changelog"])
            self.assertGreater(len(d["text"]), 50)

    def test_render(self):
        out = prompts.render("planner", goal="G", last_step="L", state="S")
        self.assertIn("Goal: G", out)
        self.assertNotIn("{{", out)

    def test_render_missing_raises(self):
        with self.assertRaises(prompts.PromptError):
            prompts.render("planner", goal="G")

    def test_unknown_prompt(self):
        with self.assertRaises(prompts.PromptError):
            prompts.load("nope")

    def test_no_cite_markers(self):
        for n in prompts.list_prompts():
            self.assertNotIn("[cite:", prompts.load(n)["text"])

    def test_smartness_prompts_joined(self):
        import smartness
        out = smartness.planner_prompt("G", "L", "S")
        self.assertIn("Goal: G", out)
        self.assertIn("Pichhla kadam: L", out)
        rv = smartness.review_prompt("X", "E")
        self.assertIn("Change: X", rv)

    def test_plan_records_prompt_version(self):
        import tempfile
        import smartness
        old = smartness.TASKS
        f = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        f.close()
        try:
            smartness.TASKS = f.name
            t = smartness.plan("g", ["a", "b"])
            self.assertEqual(t["prompt"]["name"], "planner")
            self.assertTrue(t["prompt"]["version"])
        finally:
            smartness.TASKS = old
            os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()


def test_effort_block_levels():
    import prompts as P
    for lv in ("low", "medium", "high", "xhigh"):
        b = P.effort_block(lv)
        assert lv in b and b.startswith("[reasoning_effort=")
    try:
        P.effort_block("ultra")
        assert False, "galat level accept ho gaya"
    except P.PromptError:
        pass
