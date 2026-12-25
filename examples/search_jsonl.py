"""Run with python -m examples.search_jsonl from the repository root."""

import json
from collections.abc import Iterable, Iterator
from io import StringIO

from uzmatch import finditer

ROWS = r"""
{"id": 1, "name": "Yangi \u0422ошкент"}
{"id": 2, "name": "Chirchiq", "notes": "Toshkent"}
{"id": 3, "name": null}
{"id": 4}
not valid JSON
{"id": 5, "name": "Toshkent va Toshkent"}
"""


def search_names(
    lines: Iterable[str], query: str
) -> Iterator[tuple[int, str, int, int]]:
    """Skip blanks, invalid JSON and rows without an integer ID or string name."""
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(row, dict) or type(row.get("id")) is not int:
            continue
        name = row.get("name")
        if isinstance(name, str):
            for match in finditer(name, query):
                # Offsets index the decoded name, not the serialized JSON line.
                yield row["id"], name[match.start : match.end], match.start, match.end


if __name__ == "__main__":
    # A UTF-8 text file can be passed directly in place of StringIO.
    results = list(search_names(StringIO(ROWS), "Toshkent"))
    assert results == [
        (1, "Тошкент", 6, 13),
        (5, "Toshkent", 0, 8),
        (5, "Toshkent", 12, 20),
    ]
    for record_id, text, start, end in results:
        print(f"{record_id}: {text} [{start}:{end}]")
