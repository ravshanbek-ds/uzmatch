"""Stream matching spans as UTF-8 JSON Lines."""

import argparse
import json
import sys
from contextlib import nullcontext
from dataclasses import asdict
from importlib.metadata import PackageNotFoundError, version

from . import Query


def _invalid_constant(value: str) -> None:
    raise ValueError(value)


def _json_text(raw: str, field: str) -> str | None:
    if not raw.strip():
        return None
    try:
        row = json.loads(raw, parse_constant=_invalid_constant)
    except (ValueError, RecursionError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(row, dict):
        raise TypeError("expected a JSON object")
    value = row.get(field)
    if not isinstance(value, str):
        return None
    if any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        raise ValueError("unpaired surrogate in JSON field")
    return value


def main() -> int:
    if hasattr(sys.stdin, "reconfigure") and not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8-sig", errors="strict")
    if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        prog="uzmatch",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  echo Toshkent | uzmatch toshkent
  uzmatch toshkent places.txt --whole-word
  uzmatch olma data.jsonl --json-field name

Line numbers are one-based. Positions are zero-based
with an exclusive end, relative to the line or decoded field.
Exit codes: 0 matches found, 1 no matches, 2 invalid input.""",
    )
    try:
        release = version("uzmatch")
    except PackageNotFoundError:
        release = "source checkout"
    parser.add_argument("--version", action="version", version=f"%(prog)s {release}")
    parser.add_argument("query", help="Literal text in Uzbek Latin or Cyrillic")
    parser.add_argument(
        "file", nargs="?", default="-", help="UTF-8 input file (default: stdin)"
    )
    parser.add_argument("--loose", action="store_true", help="Ignore apostrophes")
    parser.add_argument("--whole-word", action="store_true", help="Require word boundaries")
    parser.add_argument("--count", action="store_true", help="Print only the total match count")
    parser.add_argument(
        "--json-field", metavar="KEY", help="Search a top-level string field in JSON Lines"
    )
    args = parser.parse_args()
    try:
        query = Query(args.query, loose=args.loose, whole_word=args.whole_word)
    except ValueError as exc:
        parser.error(str(exc))
    name = "stdin" if args.file == "-" else args.file
    count = 0
    try:
        with (
            nullcontext(sys.stdin)
            if args.file == "-"
            else open(args.file, encoding="utf-8-sig")
        ) as source:
            for line, raw in enumerate(source, 1):
                if args.json_field is None:
                    text = raw.rstrip("\r\n")
                else:
                    try:
                        text = _json_text(raw, args.json_field)
                    except (TypeError, ValueError) as exc:
                        parser.error(f"{name}:{line}: {exc}")
                    if text is None:
                        continue
                for match in query.finditer(text):
                    count += 1
                    if not args.count:
                        print(json.dumps({"line": line, **asdict(match)}, ensure_ascii=False))
    except UnicodeDecodeError:
        parser.error(f"{name}: invalid UTF-8 input")
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    if args.count:
        print(count)
    return 0 if count else 1


if __name__ == "__main__":
    sys.exit(main())
