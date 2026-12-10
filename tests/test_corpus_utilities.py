import csv
from pathlib import Path
import tempfile
import unittest

from pypdf import PdfReader, PdfWriter

from analysis.count_khakas_characters import count_characters
from merge_tables.export_text_column import export_text_column
from pdf.split_pdf import split_pdf


class CorpusUtilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)

    def test_counts_khakas_letters_case_insensitively(self):
        source = self.directory / "input.txt"
        source.write_text("Ӧӧ Іі Ӱ Ң 42!", encoding="utf-8")
        counts = count_characters(source)
        self.assertEqual({key: counts[key] for key in "ӧіӱң"}, {"ӧ": 2, "і": 2, "ӱ": 1, "ң": 1})
        self.assertNotIn("4", counts)

    def test_exports_text_column_with_minimum_length(self):
        source = self.directory / "input.csv"
        output = self.directory / "output.txt"
        with source.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerows([["text", "id"], ["Аал", "1"], ["Чахсы, аал", "2"], ["Чахсы кӱн", "3"]])
        self.assertEqual(export_text_column(source, output, column="text", min_words=2), 2)
        self.assertEqual(output.read_text(), "Чахсы, аал\n\n#####\n\nЧахсы кӱн\n")
        with self.assertRaises(FileExistsError):
            export_text_column(source, output, column="text", min_words=2)

    def test_splits_pdf_without_overlapping_pages(self):
        source = self.directory / "input.pdf"
        writer = PdfWriter()
        for page_number in range(1, 8):
            writer.add_blank_page(width=100 + page_number, height=200)
        writer.write(source)
        for kwargs in ({"pages_per_part": 3}, {"after_pages": [3, 6]}):
            out = self.directory / next(iter(kwargs))
            parts = split_pdf(source, out, **kwargs)
            pages = [[int(page.mediabox.width) for page in PdfReader(p).pages] for p in parts]
            self.assertEqual(pages, [[101, 102, 103], [104, 105, 106], [107]])
        bad_output = self.directory / "invalid"
        with self.assertRaises(ValueError):
            split_pdf(source, bad_output, after_pages=[6, 3])
        self.assertFalse(bad_output.exists())
