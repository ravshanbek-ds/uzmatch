"""Compare the browser demo with the Python package on this branch."""

import json
import subprocess
from pathlib import Path

from uzmatch import finditer

# name, text, query, loose, whole_word
CASES = [
    ("emoji offsets", "🍎olma 🍏олма", "olma", False, False),
    ("apostrophe variants", "Qo‘qon Қўқон Qoʻqon", "qo'qon", False, False),
    ("loose apostrophes", "G’isht Ғишт", "gisht", True, False),
    ("expanded letters", "Чой ва choy", "choy", False, False),
    ("no partial expansion", "Ч Ш", "h", False, False),
    ("whole words", "Тошкентда Toshkent, Тошкент", "toshkent", False, True),
    ("empty query", "olma", "", False, False),
    ("empty after normalization", "olma", "’", True, False),
]

# Load the browser script unchanged. Only JSON data travels over stdin.
NODE = """
const fs = require("node:fs");
const vm = require("node:vm");
const context = {};
vm.runInNewContext(fs.readFileSync("docs/match.js", "utf8"), context);
const cases = JSON.parse(fs.readFileSync(0, "utf8"));
const results = {};
for (const [name, ...args] of cases) {
    results[name] = context.search(...args);
}
process.stdout.write(JSON.stringify(results));
"""


def python_spans(text, query, loose, whole_word):
    try:
        hits = finditer(text, query, loose=loose, whole_word=whole_word)
        return [[hit.start, hit.end] for hit in hits]
    except ValueError:
        return None  # JS returns null for invalid queries, [] for no matches.


def main():
    output = subprocess.check_output(
        ["node", "-e", NODE],
        cwd=Path(__file__).resolve().parent,
        input=json.dumps(CASES).encode("utf-8"),
    )
    results = json.loads(output)
    for name, *args in CASES:
        expected = python_spans(*args)
        actual = results.get(name, "missing")
        if actual != expected:
            raise SystemExit(f"{name}: Python {expected!r}, JavaScript {actual!r}")
    print(f"All {len(CASES)} search cases passed.")


if __name__ == "__main__":
    main()
