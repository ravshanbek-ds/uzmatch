import unittest

from uzmatch import Query, finditer


class QueryTests(unittest.TestCase):
    def test_reuse(self):
        query = Query("olma", loose=True, whole_word=True)
        left = query.finditer("Ölma olmalar олма")
        self.assertEqual(next(left).text, "Ölma")
        self.assertEqual(list(query.finditer("olmalar")), [])
        self.assertEqual([m.start for m in left], [13])
        self.assertEqual(next(query.finditer("olma")).start, 0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            Query("'", loose=True)
        matches = finditer("", "'", loose=True)
        with self.assertRaises(ValueError):
            next(matches)
