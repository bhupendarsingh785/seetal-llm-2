#!/usr/bin/env python3
"""plugin_registry.py — SEETAL plugin registry ("everything is a plugin").

DeepSeek Harness (dsh) se idea: har tool / provider / skill / hook ek plugin hai.

  from plugin_registry import registry, plugin

  @plugin(name="echo", kind="tool", description="text wapas", capabilities=["text"])
  def echo(text, **kw):
      return {"text": text}

  registry().call("echo", text="hi")     # -> {"text": "hi"}

Kinds: tool | provider | skill | hook
Directory load: plugins/*.py me `PLUGIN = {"name": ..., "kind": ..., "fn": ..., ...}` rakho.

CLI:
  python3 plugin_registry.py list
  python3 plugin_registry.py load plugins
  python3 plugin_registry.py call echo '{"text": "hi"}'
"""
from __future__ import annotations

import importlib.util
import json
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

ROOT = os.path.dirname(os.path.abspath(__file__))
REGISTRY_PATH = os.path.join(ROOT, "reports", "plugins.json")

KNOWN_KINDS = ("tool", "provider", "skill", "hook")   # sirf default naam — koi limit nahi


class PluginError(ValueError):
    pass


@dataclass
class Plugin:
    name: str
    fn: Callable[..., Any]
    kind: str = "tool"
    description: str = ""
    version: str = "0.1.0"
    capabilities: List[str] = field(default_factory=list)
    enabled: bool = True
    source: str = ""
    registered_at: str = ""

    def meta(self) -> dict:
        return {"name": self.name, "kind": self.kind, "description": self.description,
                "version": self.version, "capabilities": list(self.capabilities),
                "enabled": self.enabled, "source": self.source,
                "registered_at": self.registered_at}


class Registry:
    def __init__(self):
        self._plugins: Dict[str, Plugin] = {}
        self._hooks: Dict[str, List[Callable]] = {}

    # ---------- plugins ----------
    def register(self, plugin: Plugin) -> Plugin:
        if plugin.name in self._plugins:
            raise PluginError(f"plugin already registered: {plugin.name}")
        if not isinstance(plugin.kind, str) or not plugin.kind.strip():
            raise PluginError("kind khali nahi ho sakta")
        if not callable(plugin.fn):
            raise PluginError(f"plugin fn callable nahi: {plugin.name}")
        if not plugin.registered_at:
            plugin.registered_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        self._plugins[plugin.name] = plugin
        return plugin

    def unregister(self, name: str) -> bool:
        return self._plugins.pop(name, None) is not None

    def get(self, name: str) -> Plugin:
        p = self._plugins.get(name)
        if p is None:
            raise PluginError(f"plugin nahi mila: {name}")
        return p

    def names(self, kind: Optional[str] = None) -> List[str]:
        return sorted(n for n, p in self._plugins.items() if kind is None or p.kind == kind)

    def by_kind(self, kind: str) -> List[Plugin]:
        return [p for p in self._plugins.values() if p.kind == kind]

    def enable(self, name: str, on: bool = True) -> None:
        self.get(name).enabled = on

    def call(self, name: str, **kwargs) -> Any:
        p = self.get(name)
        if not p.enabled:
            raise PluginError(f"plugin disabled: {name}")
        return p.fn(**kwargs)

    def to_dict(self) -> dict:
        return {"plugins": [p.meta() for p in self._plugins.values()]}

    def save(self, path: str = REGISTRY_PATH) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        json.dump(self.to_dict(), open(tmp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        os.replace(tmp, path)      # atomic

    # ---------- hooks ----------
    def on(self, event: str, fn: Callable) -> None:
        self._hooks.setdefault(event, []).append(fn)

    def emit(self, event: str, payload: Any = None) -> List[Any]:
        return [fn(payload) for fn in self._hooks.get(event, [])]


_DEFAULT = Registry()


def registry() -> Registry:
    return _DEFAULT


def plugin(name: Optional[str] = None, kind: str = "tool", description: str = "",
           version: str = "0.1.0", capabilities: Optional[List[str]] = None):
    """Decorator — function ko plugin bana ke default registry me register karta hai."""
    def deco(fn: Callable) -> Callable:
        desc = description or (fn.__doc__ or "").strip().split("\n")[0]
        _DEFAULT.register(Plugin(name=name or fn.__name__, fn=fn, kind=kind,
                                 description=desc, version=version,
                                 capabilities=list(capabilities or []),
                                 source=getattr(fn, "__module__", "")))
        fn.__plugin__ = True
        return fn
    return deco


def load_dir(path: str, reg: Optional[Registry] = None) -> List[str]:
    """plugins/*.py load karo — har file me `PLUGIN = {name, kind, fn, ...}` dict."""
    reg = reg or _DEFAULT
    loaded: List[str] = []
    if not os.path.isdir(path):
        return loaded
    for f in sorted(os.listdir(path)):
        if not f.endswith(".py") or f.startswith("_"):
            continue
        full = os.path.join(path, f)
        spec = importlib.util.spec_from_file_location(f"seetal_plugin_{f[:-3]}", full)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        d = getattr(mod, "PLUGIN", None)
        if not isinstance(d, dict) or "fn" not in d:
            continue
        d = dict(d)
        fn = d.pop("fn")
        p = Plugin(fn=fn, source=os.path.basename(full), **d)
        reg.register(p)
        loaded.append(p.name)
    return loaded


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="SEETAL plugin registry")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list")
    l = sub.add_parser("load")
    l.add_argument("path", default=os.path.join(ROOT, "plugins"), nargs="?")
    c = sub.add_parser("call")
    c.add_argument("name")
    c.add_argument("args", nargs="?", default="{}")
    a = ap.parse_args(argv)

    reg = registry()
    if a.cmd == "load":
        names = load_dir(a.path, reg)
        print("loaded:", names)
        return 0
    if a.cmd == "call":
        if a.name not in reg.names():
            load_dir(os.path.join(ROOT, "plugins"), reg)   # naye process me auto-load
        print(json.dumps(reg.call(a.name, **json.loads(a.args)), ensure_ascii=False)[:1000])
        return 0
    for n in reg.names():
        p = reg.get(n)
        print(f"{n:16s} {p.kind:8s} v{p.version}  {p.description[:60]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
