"""clock plugin — abhi ka UTC time."""
import time

PLUGIN = {
    "name": "clock",
    "kind": "tool",
    "description": "abhi ka UTC time",
    "capabilities": ["time"],
    "fn": lambda **kw: {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
}
