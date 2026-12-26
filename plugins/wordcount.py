"""wordcount plugin — text me shabd gino."""

PLUGIN = {
    "name": "wordcount",
    "kind": "tool",
    "description": "text me shabd gino",
    "capabilities": ["text"],
    "fn": lambda text="", **kw: {"words": len(text.split())},
}
