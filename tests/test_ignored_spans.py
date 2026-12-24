import unittest

from uzmatch import Match, finditer


class IgnoredSpanTests(unittest.TestCase):
    def assert_spans(
        self, text: str, query: str, expected: list[Match], *, loose: bool = False
    ) -> None:
        hits = list(finditer(text, query, loose=loose))
        self.assertEqual(hits, expected)
        for hit in hits:
            self.assertEqual(text[hit.start : hit.end], hit.text)

    def test_repeated_apostrophes_in_loose_and_strict_search(self) -> None:
        text = "''ma’’lum''"
        self.assert_spans(text, "malum", [Match(2, 9, "ma’’lum")], loose=True)
        self.assert_spans(text, "malum", [])

    def test_consecutive_soft_signs_between_letters(self) -> None:
        self.assert_spans("ььаььбьь", "ab", [Match(2, 6, "аььб")])

    def test_adjacent_matches_exclude_separator_after_expansion(self) -> None:
        self.assert_spans(
            "''а’’ш’’а’’ш''",
            "ash",
            [Match(2, 6, "а’’ш"), Match(8, 12, "а’’ш")],
            loose=True,
        )
