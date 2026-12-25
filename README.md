# UzMatch · Uzbek text search for Python

**Find Uzbek text across Latin and Cyrillic scripts. Highlight the original spelling.**

[Live demo](https://ravshanbek-ds.github.io/uzmatch/#en) · [PyPI](https://pypi.org/project/uzmatch/) · [Oʻzbekcha qoʻllanma](https://github.com/ravshanbek-ds/uzmatch/blob/main/README.uz.md) · [Try in Colab](https://colab.research.google.com/github/ravshanbek-ds/uzmatch/blob/main/examples/quickstart.ipynb) · [SQLite example](https://github.com/ravshanbek-ds/uzmatch/blob/main/examples/catalog.py)

Python 3.10+ · MIT · No runtime dependencies

**UzMatch 0.4.0** · [PyPI](https://pypi.org/project/uzmatch/) · One query for `oʻzbekiston` finds `Ўзбекистон`, `O‘zbekiston` and `Özbekiston`. Use `--count` to count matches across lines. [Find a first task](https://github.com/ravshanbek-ds/uzmatch/issues?q=is%3Aopen%20is%3Aissue%20label%3A%22good%20first%20issue%22%20no%3Aassignee%20comments%3A0) or [read the contribution guide](https://github.com/ravshanbek-ds/uzmatch/blob/main/CONTRIBUTING.md).

A customer types `o'zbekiston`. The document says `Ўзбекистон`. UzMatch returns the exact substring and its location, even when one Cyrillic character expands into several Latin characters.

```python
from uzmatch import finditer

text = "Тошкент — Ўзбекистон | O‘zbekiston"
for hit in finditer(text, "o'zbekiston"):
    print(hit.start, hit.end, text[hit.start : hit.end])
```

```text
10 20 Ўзбекистон
23 34 O‘zbekiston
```

## Install

```sh
python -m pip install uzmatch
```

Try the [browser demo](https://ravshanbek-ds.github.io/uzmatch/#en) without installing anything. Choose a sample or enter your own text, then copy the matching Python code. The Python package runs locally.

## Highlight a result on a web page

```python
from uzmatch import highlight_html

print(highlight_html("Қўқон & Qo‘qon", "qoqon", loose=True))
# <mark>Қўқон</mark> &amp; <mark>Qo‘qon</mark>
```

Pass plain text. The function escapes both matched and unmatched text and returns a fragment for the body of an HTML page. Keep it out of JavaScript, CSS and HTML attributes.

## Choose how to match

| Input | Query | Option | Matches |
| --- | --- | --- | --- |
| `Ғиждувон` | `g'ijduvon` | default | `Ғиждувон` |
| `Qo‘qon Қўқон` | `qoqon` | `loose=True` | `Qo‘qon`, `Қўқон` |
| `Тошкентда Toshkent` | `toshkent` | `whole_word=True` | `Toshkent` |
| `olma oʻlma` | `olma` | default | `olma` |
| `Toşkent Тошкент` | `toshkent` | default | `Toşkent`, `Тошкент` |

`finditer(text, query, *, loose=False, whole_word=False)` yields non-overlapping `Match(start, end, text)` objects in order. Offsets are Python string indices, with the end excluded. They count Unicode code points, not bytes. An empty search key raises `ValueError` when iteration starts.

For exact lookup in a table, build keys once and keep every original label in each group.

```python
from collections import defaultdict
from uzmatch import search_key

places = defaultdict(list)
for name in ["Qoʻqon", "Қўқон", "Qarshi"]:
    places[search_key(name)].append(name)

assert places[search_key("qo'qon")] == ["Qoʻqon", "Қўқон"]
```

## Search JSON Lines (0.4.0)

Given a line like `{"name":"Yangi Тошкент","notes":"Toshkent"}` in `places.jsonl`, search just the name:

```sh
uzmatch toshkent places.jsonl --json-field name
```

```jsonl
{"line": 1, "start": 6, "end": 13, "text": "Тошкент"}
```

Offsets index the decoded field. The key is literal and top-level. Blank lines and missing or non-string fields are skipped. Invalid JSON or a non-object row stops the search with exit code 2 and the physical line number. Earlier output may already have printed. Use `--count` to count matches or omit the file for stdin.

For repeated searches, prepare a query once. An empty search key raises `ValueError` at construction.

```python
from uzmatch import Query

query = Query("toshkent", whole_word=True)
for name in ["Тошкент", "Toşkent", "Toshkentda"]:
    print([hit.text for hit in query.finditer(name)])
```

## Search a file

From the repository root, run the example or substitute a UTF-8 file. Omit the file to read standard input.

```sh
uzmatch toshkent examples/places.txt --whole-word
```

```jsonl
{"line": 1, "start": 0, "end": 7, "text": "Тошкент"}
{"line": 2, "start": 13, "end": 21, "text": "Toshkent"}
```

Use `uzmatch olma --count` to print only the number of matches. Two occurrences on one line and one on the next produce `3`. A miss prints `0` and exits with code 1.

The CLI processes one line at a time. Line numbers start at 1, and offsets start at 0 on each line. Exit codes are 0 for matches, 1 for no matches, and 2 for invalid input. Use `--loose` for queries typed without apostrophes.

To search for a literal query that starts with a dash, put `--` before it so it is not read as an option (put flags such as `--whole-word` before the `--`):

```sh
python -m uzmatch -- -test
```

With the input line `a -test b`, this prints:

```jsonl
{"line": 1, "start": 2, "end": 7, "text": "-test"}
```

If you see `places.txt: invalid UTF-8 input`, reopen the named file with its original encoding and save a copy as UTF-8. For `stdin: invalid UTF-8 input`, check the encoding of the program sending text to UzMatch. When processing a stream, check the exit code even if some matches have already printed.

## Matching rules and limits

- Matching is literal and case insensitive. Straight, curly and modifier apostrophes share one search key. Latin `oʻ` and `gʻ` remain distinct from `o` and `g` by default. A quote immediately after o or g can be interpreted as a letter mark.
- The new Latin letters `ö`, `ğ`, `ş`, `ç` share keys with `oʻ`, `gʻ`, `sh`, `ch`. This also applies to other languages, so `Köln` has the key `ko'ln`. A match cannot start or end inside a single new letter.
- `loose=True` ignores apostrophes and can merge different words. Keep the source text for display and avoid using these keys as unique identifiers.
- Cyrillic `ш`, `ч`, `ц` map to `sh`, `ch`, `ts`. A match cannot start or end inside a single expanded Cyrillic character. The soft sign is ignored. Initial `е` and `е` after vowels or signs map to `ye`.
- These are search heuristics. Spelling exceptions, suffix removal, typo correction and translation are outside the scope of this release.

## Contribute

**New to open source?** [Choose a first issue](https://github.com/ravshanbek-ds/uzmatch/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22). You can write in Uzbek or English. Try a [test for consecutive apostrophes](https://github.com/ravshanbek-ds/uzmatch/issues/19), an [HTML highlighting example](https://github.com/ravshanbek-ds/uzmatch/issues/35), or a [browser accessibility fix](https://github.com/ravshanbek-ds/uzmatch/issues/12). Check the comments before starting, share your approach and link the issue in your pull request.

Use `main` for the Python package and guides. For browser tasks, start from `gh-pages` and target `gh-pages` when opening the PR.

Found a spelling we missed? [Send a small example](https://github.com/ravshanbek-ds/uzmatch/issues/new?template=matching.md) in Uzbek or English. Include the text, query and expected match. Use invented examples without personal information.

[Contributing](https://github.com/ravshanbek-ds/uzmatch/blob/main/CONTRIBUTING.md) · [Changelog](https://github.com/ravshanbek-ds/uzmatch/blob/main/CHANGELOG.md) · [MIT license](https://github.com/ravshanbek-ds/uzmatch/blob/main/LICENSE)
