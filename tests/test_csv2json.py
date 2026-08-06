import tempfile
import unittest
from pathlib import Path

from src import csv2json


class HeaderTest(unittest.TestCase):
    def test_fills_blank_names(self):
        self.assertEqual(csv2json.normalise_header(["a", "", "c"]), ["a", "column_2", "c"])

    def test_deduplicates_repeated_names(self):
        self.assertEqual(csv2json.normalise_header(["id", "id"]), ["id", "id_2"])


class ReadCsvTest(unittest.TestCase):
    def test_reads_records_in_order(self):
        handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        handle.write("id,name\n1,alpha\n2,beta\n")
        handle.close()
        path = Path(handle.name)
        self.addCleanup(path.unlink)
        _, records = csv2json.read_csv(path)
        self.assertEqual(records[1]["name"], "beta")
