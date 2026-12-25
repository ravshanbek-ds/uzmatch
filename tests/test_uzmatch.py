import json
import subprocess
import sys
import unittest

from uzmatch import Match, finditer, search_key


def hits(text, query, **kwargs):
    return [match.text for match in finditer(text, query, **kwargs)]


class SearchTests(unittest.TestCase):
    def test_mixed_scripts(self):
        text = "Ўзбекистон, O‘zbekiston, O'zbekiston"
        self.assertEqual(hits(text, "oʻzbekiston"), text.split(", "))

    def test_offsets_after_digraphs_and_emoji(self):
        text = "🚆 Шаҳар: Чирчиқ!"
        self.assertEqual(list(finditer(text, "chirchiq")), [Match(9, 15, "Чирчиқ")])

    def test_bidirectional(self):
        self.assertEqual(hits("Toshkent Тошкент", "ТОШКЕНТ"), ["Toshkent", "Тошкент"])

    def test_marks(self):
        for mark in "'ʻʼ‘’`´ʹ＇":
            with self.subTest(mark=mark):
                self.assertEqual(search_key(f"G{mark}isht"), search_key("Ғишт"))

    def test_hard_sign(self):
        self.assertEqual(hits("маъно", "ma’no"), ["маъно"])

    def test_distinct_letters(self):
        self.assertEqual(hits("olma oʻlma ўлма", "olma"), ["olma"])
        self.assertEqual(hits("gʻisht ғишт", "g"), [])

    def test_loose_search(self):
        self.assertEqual(hits("Qo‘qon Қўқон", "qoqon", loose=True), ["Qo‘qon", "Қўқон"])
        self.assertEqual(hits("bog‘", "bog", loose=True), ["bog‘"])

    def test_no_partial_expansion(self):
        self.assertEqual(hits("Ш Ш Ч", "h"), [])
        self.assertEqual(hits("Шш", "sh"), ["Ш", "ш"])

    def test_nonoverlapping(self):
        self.assertEqual(hits("aaaaa", "aa"), ["aa", "aa"])

    def test_whole_words(self):
        self.assertEqual(
            hits("Тошкентда (Toshkent) Toshkent_1", "toshkent", whole_word=True), ["Toshkent"]
        )
        self.assertEqual(hits("маъно ‘ma’", "ma", whole_word=True), ["ma"])

    def test_e_and_ye(self):
        self.assertEqual(search_key("Ер етти поезд кел"), "yer yetti poyezd kel")

    def test_decomposed_letters(self):
        text = "У\u0306збек и\u0306 е\u0308"
        self.assertEqual(search_key(text), "o'zbek y yo")
        self.assertEqual(next(finditer(text, "Ўзбек")), Match(0, 6, text[:6]))

    def test_original_span_with_ignored_marks(self):
        m = next(finditer("🌱 Ўрта Осиё", "orta osiyo", loose=True))
        self.assertEqual(m, Match(2, 11, "Ўрта Осиё"))

    def test_literal_query(self):
        self.assertEqual(hits("C++ C#", "c++"), ["C++"])

    def test_empty_key(self):
        for query in ["", "ь", "'"]:
            with self.assertRaises(ValueError):
                list(finditer("a", query, loose=True))


class CLITests(unittest.TestCase):
    def invoke(self, *args, text="Китоб\nТошкент!\n"):
        return subprocess.run(
            [sys.executable, "-m", "uzmatch", *args],
            check=False,
            input=text,
            encoding="utf-8",
            capture_output=True,
        )

    def test_help_examples(self):
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0)
        for phrase in (
            "echo Toshkent | uzmatch",
            "places.txt --whole-word",
            "one-based",
            "zero-based",
            "exclusive end",
            "1 no matches",
            "2 invalid input",
        ):
            self.assertIn(phrase, " ".join(result.stdout.split()))

    def test_json_field_offsets(self):
        data = '\n{"notes":"Toshkent"}\n{"name":null}\n{"name":12}\n'
        data += '{"name":"🍎 \\u0422ошкент Toşkent"}\n'
        result = self.invoke("toshkent", "--json-field", "name", text=data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [json.loads(s) for s in result.stdout.splitlines()],
            [
                {"line": 5, "start": 2, "end": 9, "text": "Тошкент"},
                {"line": 5, "start": 10, "end": 17, "text": "Toşkent"},
            ],
        )

    def test_json_count(self):
        result = self.invoke(
            "--count",
            "--whole-word",
            "--loose",
            "olma",
            "--json-field",
            "a.b",
            text='{"a.b":"ölma olmalar olma"}\n',
        )
        self.assertEqual((result.returncode, result.stdout), (0, "2\n"))

    def test_json_missing(self):
        result = self.invoke("olma", "--json-field", "name", text='{"notes":"olma"}')
        self.assertEqual((result.returncode, result.stdout), (1, ""))

    def test_json_error(self):
        for bad in ("[1]", "{", '{"name":NaN}', r'{"name":"\ud800"}'):
            result = self.invoke(
                "--count", "olma", "--json-field", "name", text='{"name":"olma"}\n' + bad
            )
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            self.assertIn("stdin:2:", result.stderr)

    def test_stream(self):
        r = self.invoke("toshkent", "--whole-word")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            json.loads(r.stdout), {"line": 2, "start": 0, "end": 7, "text": "Тошкент"}
        )

    def test_count_spans_across_scripts(self):
        result = self.invoke("--count", "olma", text="olma olma\nолма\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "3\n")

    def test_count_no_results(self):
        result = self.invoke("Buxoro", "--count")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "0\n")

    def test_count_invalid_query(self):
        result = self.invoke("--count", "'", "--loose")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

    def test_no_results(self):
        self.assertEqual(self.invoke("Buxoro").returncode, 1)

    def test_invalid_query(self):
        self.assertEqual(self.invoke("'", "--loose").returncode, 2)
