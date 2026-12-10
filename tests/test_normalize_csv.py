import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "nllb_preprocess" / "normalize_csv.py"


class NormalizeCsvTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.source = self.directory / "input.csv"
        self.output = self.directory / "output.csv"

    def run_cli(self, *columns):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(self.source),
             str(self.output), "--columns", *columns],
            cwd=self.directory, capture_output=True, text=True,
        )

    def test_normalizes_selected_columns_and_preserves_metadata(self):
        original = 'kjh,ru,id,meta\n"  Аал-кӱн\u200b — чахсы.  ",«Слово»,007,"с запятой, да"\n,нет,008,\n'
        self.source.write_text(original, encoding="utf-8-sig")
        result = self.run_cli("kjh", "ru")
        self.assertEqual(result.returncode, 0, result.stderr)
        with self.output.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows, [
            ["kjh", "ru", "id", "meta"],
            ["Аал-кӱн  - чахсы.", '"Слово"', "007", "с запятой, да"],
            ["", "нет", "008", ""],
        ])
        self.assertEqual(self.source.read_text(encoding="utf-8-sig"), original)

    def test_refuses_to_overwrite_and_reports_missing_columns(self):
        self.source.write_text("kjh\nсӧс\n", encoding="utf-8")
        result = self.run_cli("ru")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("ru", result.stderr)
        self.assertFalse(self.output.exists())
        self.output.write_text("keep", encoding="utf-8")
        self.assertEqual(self.run_cli("kjh").returncode, 2)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "keep")

    def test_bad_row_leaves_no_output(self):
        self.source.write_text("kjh,ru\nсӧс,слово\nлишнее,поле,здесь\n", encoding="utf-8")
        self.assertEqual(self.run_cli("kjh").returncode, 2)
        self.assertFalse(self.output.exists())
