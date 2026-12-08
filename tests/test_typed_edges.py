import unittest

from src import csv2json


class TypedEdgeCaseTest(unittest.TestCase):
    def test_blank_cell_becomes_null(self):
        converted = csv2json.convert([{"note": ""}], typed=True)
        self.assertEqual(converted, [{"note": None}])

    def test_padded_numbers_lose_zeros(self):
        converted = csv2json.convert([{"id": "007"}], typed=True)
        self.assertEqual(converted, [{"id": 7}])

    def test_negative_and_float_strings(self):
        converted = csv2json.convert([{"delta": "-3", "ratio": "2.5"}], typed=True)
        self.assertEqual(converted, [{"delta": -3, "ratio": 2.5}])
