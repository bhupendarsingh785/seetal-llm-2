"""plugin_registry.py — register/call/hooks/load_dir + koi limit nahi (control audit)."""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import plugin_registry as pr  # noqa: E402


def make(name, kind="tool", fn=None):
    return pr.Plugin(name=name, fn=fn or (lambda **kw: {"ok": name}), kind=kind)


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.reg = pr.Registry()

    def test_register_and_call(self):
        self.reg.register(make("echo", fn=lambda text="": {"text": text}))
        self.assertEqual(self.reg.call("echo", text="hi"), {"text": "hi"})

    def test_duplicate_raises(self):
        self.reg.register(make("a"))
        with self.assertRaises(pr.PluginError):
            self.reg.register(make("a"))

    def test_unknown_raises(self):
        with self.assertRaises(pr.PluginError):
            self.reg.call("nope")

    def test_disable(self):
        self.reg.register(make("a"))
        self.reg.enable("a", False)
        with self.assertRaises(pr.PluginError):
            self.reg.call("a")
        self.reg.enable("a", True)
        self.assertEqual(self.reg.call("a"), {"ok": "a"})

    def test_unregister(self):
        self.reg.register(make("a"))
        self.assertTrue(self.reg.unregister("a"))
        self.assertFalse(self.reg.unregister("a"))

    def test_any_kind_allowed(self):
        # pehle whitelist limit thi — ab nahi
        self.reg.register(make("weird", kind="my-own-kind"))
        self.assertEqual(self.reg.call("weird"), {"ok": "weird"})
        self.assertEqual(self.reg.names("my-own-kind"), ["weird"])

    def test_no_count_cap(self):
        for i in range(500):
            self.reg.register(make(f"p{i}"))
        self.assertEqual(len(self.reg.names()), 500)

    def test_hooks(self):
        seen = []
        self.reg.on("x", lambda p: seen.append(p))
        self.assertEqual(self.reg.emit("x", 1), [None])
        self.assertEqual(seen, [1])

    def test_save(self):
        self.reg.register(make("a"))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "plugins.json")
            self.reg.save(p)
            d2 = json.load(open(p))
            self.assertEqual(d2["plugins"][0]["name"], "a")
            self.assertFalse(os.path.exists(p + ".tmp"))

    def test_load_dir(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "p.py"), "w").write(
                "PLUGIN = {'name': 'demo', 'kind': 'tool', 'description': 'd', 'fn': lambda **kw: {'ok': 1}}\n")
            names = pr.load_dir(d, self.reg)
            self.assertEqual(names, ["demo"])
            self.assertEqual(self.reg.call("demo"), {"ok": 1})

    def test_repo_plugins_textstats(self):
        names = pr.load_dir(os.path.join(ROOT, "plugins"), self.reg)
        self.assertIn("textstats", names)
        out = self.reg.call("textstats", text="a b c\nd")
        self.assertEqual(out["words"], 4)
        self.assertEqual(out["chars"], 7)
        self.assertEqual(out["lines"], 2)

    def test_no_network_code(self):
        src = open(os.path.join(ROOT, "plugin_registry.py"), encoding="utf-8").read()
        for bad in ("urllib", "requests", "socket", "subprocess"):
            self.assertNotIn(bad, src)


if __name__ == "__main__":
    unittest.main()
