"""tests/test_tasks.py — task ledger + resume (memory system)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


class TestTasks(unittest.TestCase):
    def test_tasks_json_exists(self):
        p = os.path.join(ROOT, "docs", "TASKS.json")
        self.assertTrue(os.path.exists(p))
        d = json.load(open(p, encoding="utf-8"))
        self.assertIn("tasks", d)
        self.assertGreater(len(d["tasks"]), 5)

    def test_each_task_has_status(self):
        d = json.load(open(os.path.join(ROOT, "docs", "TASKS.json"), encoding="utf-8"))
        for t in d["tasks"]:
            self.assertIn(t.get("status"), ("open", "done"))
            self.assertTrue(t.get("title"))

    def test_resume_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "resume.py")))


class TestNiyam(unittest.TestCase):
    def test_niyam_file_and_checker(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "docs", "NIYAM.md")))
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "niyam_check.py")))

    def test_prompt_links_niyam(self):
        s = open(os.path.join(ROOT, "prompts", "system.md"), encoding="utf-8").read()
        self.assertIn("NIYAM.md", s)
