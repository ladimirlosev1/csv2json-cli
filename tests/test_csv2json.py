import json
import tempfile
import unittest
from pathlib import Path

from src import csv2json


class HeaderTest(unittest.TestCase):
    def test_fills_blank_names(self):
        self.assertEqual(csv2json.normalise_header(["a", "", "c"]), ["a", "column_2", "c"])

    def test_deduplicates_repeated_names(self):
        self.assertEqual(csv2json.normalise_header(["id", "id", "id"]), ["id", "id_2", "id_3"])

    def test_strips_surrounding_space(self):
        self.assertEqual(csv2json.normalise_header([" name "]), ["name"])


class CsvFixture(unittest.TestCase):
    def write_csv(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        path = Path(handle.name)
        self.addCleanup(path.unlink)
        return path


class ReadCsvTest(CsvFixture):
    def test_reads_records_in_order(self):
        path = self.write_csv("id,name\n1,alpha\n2,beta\n")
        header, records = csv2json.read_csv(path)
        self.assertEqual(header, ["id", "name"])
        self.assertEqual(records, [{"id": "1", "name": "alpha"}, {"id": "2", "name": "beta"}])

    def test_skips_blank_lines(self):
        path = self.write_csv("id,name\n1,alpha\n\n2,beta\n")
        _, records = csv2json.read_csv(path)
        self.assertEqual([row["id"] for row in records], ["1", "2"])

    def test_reports_ragged_rows(self):
        path = self.write_csv("id,name\n1,alpha,extra\n")
        with self.assertRaises(csv2json.ConversionError):
            csv2json.read_csv(path)

    def test_reports_empty_file(self):
        path = self.write_csv("")
        with self.assertRaises(csv2json.ConversionError):
            csv2json.read_csv(path)

    def test_honours_custom_delimiter(self):
        path = self.write_csv("id;name\n1;alpha\n")
        _, records = csv2json.read_csv(path, delimiter=";")
        self.assertEqual(records[0]["name"], "alpha")


class ConvertTest(unittest.TestCase):
    def test_keeps_strings_by_default(self):
        rows = [{"size": "12", "flag": "true"}]
        self.assertEqual(csv2json.convert(rows), rows)

    def test_typed_values(self):
        rows = [{"size": "12", "ratio": "0.5", "flag": "true", "note": "null"}]
        converted = csv2json.convert(rows, typed=True)
        self.assertEqual(converted, [{"size": 12, "ratio": 0.5, "flag": True, "note": None}])


class MainTest(unittest.TestCase):
    def test_writes_json_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "rows.csv"
            source.write_text("id,name\n1,alpha\n", encoding="utf-8")
            target = root / "build" / "rows.json"
            self.assertEqual(csv2json.main([str(source), "--out", str(target)]), 0)
            payload = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(payload, [{"id": "1", "name": "alpha"}])

    def test_missing_input_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = csv2json.main([str(Path(tmp) / "missing.csv")])
            self.assertEqual(code, 2)

    def test_rejects_multi_character_delimiter(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "rows.csv"
            source.write_text("id,name\n1,alpha\n", encoding="utf-8")
            self.assertEqual(csv2json.main([str(source), "--delimiter", "::"]), 2)
