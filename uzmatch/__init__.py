"""Uzbek Latin/Cyrillic search with offsets into the original string."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from html import escape

__all__ = ["Match", "Query", "finditer", "highlight_html", "search_key"]

_CYR = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ё": "yo",
    "ж": "j",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "x",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "ъ": "'",
    "ь": "",
    "э": "e",
    "ю": "yu",
    "я": "ya",
    "ў": "o'",
    "қ": "q",
    "ғ": "g'",
    "ҳ": "h",
}
# The 2026 Latin alphabet replaces oʻ, gʻ, sh and ch with single letters.
_NEW_LATIN = {"ö": "o'", "ğ": "g'", "ş": "sh", "ç": "ch"}
_LETTERS = _CYR | _NEW_LATIN
_MARKS = frozenset("'ʻʼ‘’`´ʹ＇")
_BEFORE_YE = frozenset("аеёиоуэюяўъь")
_COMBINING = {
    ("у", "\u0306"): "ў",
    ("и", "\u0306"): "й",
    ("е", "\u0308"): "ё",
    ("o", "\u0308"): "ö",
    ("g", "\u0306"): "ğ",
    ("s", "\u0327"): "ş",
    ("c", "\u0327"): "ç",
}


@dataclass(frozen=True)
class Match:
    """An original substring with Python's zero-based, end-exclusive offsets."""

    start: int
    end: int
    text: str


def _units(text: str, loose: bool) -> Iterator[tuple[int, int, str]]:
    i = 0
    previous = ""
    while i < len(text):
        start = i
        ch = text[i].lower()
        i += 1
        if i < len(text) and (ch, text[i]) in _COMBINING:
            ch = _COMBINING[ch, text[i]]
            i += 1
        if ch in ("o", "g") and i < len(text) and text[i] in _MARKS:
            # Keep Latin o' and g' atomic just like Cyrillic ў and ғ.
            key = ch + "'"
            i += 1
        elif ch in _MARKS:
            key = "'"
        elif ch == "е" and (not previous.isalpha() or previous in _BEFORE_YE):
            key = "ye"
        else:
            key = _LETTERS.get(ch, ch)
        previous = ch
        if loose:
            key = key.replace("'", "")
        if key:
            yield start, i, key


def search_key(text: str, *, loose: bool = False) -> str:
    """Return a lower-case Latin lookup key. Do not use this as display text."""
    return "".join(key for _, _, key in _units(text, loose))


@dataclass(frozen=True)
class Query:
    """Prepare a literal search once for many texts. Invalid queries fail immediately."""

    query: str
    loose: bool = field(default=False, kw_only=True)
    whole_word: bool = field(default=False, kw_only=True)
    _needle: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        needle = search_key(self.query, loose=self.loose)
        if not needle:
            raise ValueError("query has no searchable characters")
        object.__setattr__(self, "_needle", needle)

    def finditer(self, text: str) -> Iterator[Match]:
        """Yield original spans for one text, independent of previous searches."""
        return _finditer(text, self._needle, self.loose, self.whole_word)


def finditer(
    text: str, query: str, *, loose: bool = False, whole_word: bool = False
) -> Iterator[Match]:
    """Yield non-overlapping literal matches in source order.

    A match never splits a character expanded by transliteration. Word
    boundaries treat letters, digits, underscores and internal marks as word
    characters. Raises ValueError if the query has no searchable characters.
    """
    yield from Query(query, loose=loose, whole_word=whole_word).finditer(text)


def _finditer(text: str, needle: str, loose: bool, whole_word: bool) -> Iterator[Match]:

    parts: list[str] = []
    # Each key position maps back to its source unit. None blocks a match
    # from starting or ending inside a multi-character expansion.
    starts: list[int | None] = []
    ends: list[int | None] = []
    for start, end, key in _units(text, loose):
        starts.append(start)
        parts.append(key)
        if len(key) > 1:
            padding = [None] * (len(key) - 1)
            starts.extend(padding)
            ends.extend(padding)
        ends.append(end)
    haystack = "".join(parts)
    del parts

    def in_word(i: int) -> bool:
        if not 0 <= i < len(haystack):
            return False
        ch = haystack[i]
        if ch == "'":
            return (
                0 < i < len(haystack) - 1
                and haystack[i - 1].isalpha()
                and haystack[i + 1].isalpha()
            )
        return ch.isalnum() or ch == "_"

    offset = 0
    while (left := haystack.find(needle, offset)) != -1:
        right = left + len(needle)
        a, b = starts[left], ends[right - 1]
        if (
            a is not None
            and b is not None
            and not (whole_word and (in_word(left - 1) or in_word(right)))
        ):
            yield Match(a, b, text[a:b])
            offset = right
        else:
            offset = left + 1


def highlight_html(
    text: str, query: str, *, loose: bool = False, whole_word: bool = False
) -> str:
    """Escape plain text and wrap matches in HTML <mark> elements.

    The result is an HTML body fragment. Pass plain text, never existing markup.
    """
    chunks: list[str] = []
    position = 0
    for hit in finditer(text, query, loose=loose, whole_word=whole_word):
        chunks.extend(
            (escape(text[position : hit.start]), "<mark>", escape(hit.text), "</mark>")
        )
        position = hit.end
    chunks.append(escape(text[position:]))
    return "".join(chunks)
