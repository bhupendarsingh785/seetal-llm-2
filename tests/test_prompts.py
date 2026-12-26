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


if __name__ == "__main__":
    unittest.main()
