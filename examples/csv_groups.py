"""Group CSV rows by strict search key while keeping every ID and name.

Run from the repository root:
    python -m examples.csv_groups

Expected output:
    1: Qo‘qon | 2: Qo‘qon | 3: Қўқон
    4: Qarshi
    5: Park, East

A shared key suggests a match. Two different places can have the same name,
so keep every record in the group instead of choosing one row per key.
"""

import csv
from collections.abc import Callable
from io import StringIO

CSV_TEXT = """id,name
1,Qo‘qon
2,Qo‘qon
3,Қўқон
4,Qarshi
5,"Park, East"
"""


def show_groups(text: str, key: Callable[[str], str]) -> None:
    rows = list(csv.DictReader(StringIO(text)))
    groups: dict[str, list[tuple[str, str]]] = {}
    for row in rows:
        name = row["name"]
        groups.setdefault(key(name), []).append((row["id"], name))

    input_ids = [row["id"] for row in rows]
    grouped_ids = [row_id for group in groups.values() for row_id, _ in group]
    assert len(set(input_ids)) == len(input_ids), "Expected unique input IDs"
    assert sorted(grouped_ids) == sorted(input_ids), "Each ID must appear exactly once"

    for group in groups.values():
        print(" | ".join(f"{row_id}: {name}" for row_id, name in group))


if __name__ == "__main__":
    from uzmatch import search_key

    # search_key uses strict matching by default.
    show_groups(CSV_TEXT, search_key)
