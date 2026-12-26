"""textstats plugin — text ke aankde: chars, words, lines, reading time."""

PLUGIN = {
    "name": "textstats",
    "kind": "tool",
    "description": "text ke aankde: chars, words, lines, reading time",
    "version": "0.1.0",
    "capabilities": ["text", "stats"],
    "fn": lambda text="", **kw: {
        "chars": len(text),
        "words": len(text.split()),
        "lines": text.count("\n") + (1 if text else 0),
        "reading_s": round(len(text.split()) / 3.3, 1),   # ~200 wpm = 3.3 words/s
    },
}
