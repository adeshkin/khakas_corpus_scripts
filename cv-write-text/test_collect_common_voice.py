import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from collect_common_voice import candidates, collect, local_csv


class CollectionTests(unittest.TestCase):
    def test_duplicates(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "extra.csv"
            path.write_text("kjh\nіҷем па-за абам!\nАба оол бала.\n", encoding="utf-8-sig")
            sources = [
                ("a", ["Аба оол бала. – Іҷем паза абам.", "іҷем паза абам!"]),
                ("b", local_csv(path, ",")),
            ]
            self.assertEqual(collect(["абаоолбала"], sources), ["Іҷем паза абам."])

    def test_length(self):
        for text in ["а ба в", " ".join(["аааа"] * 15)]:
            self.assertEqual(list(candidates(text)), [text])

    def test_spaced_letters(self):
        for text in ["К е т р и н.", "Ӧ ҷ е ң.", "Я, я, я!"]:
            self.assertEqual(list(candidates(text)), [])

    def test_filters(self):
        for text in ["Аба оол бала...", "Аба оол бала…", "АБА оол бала",
                     "Аба оол бала 1", "Аба оол бaла", "Аба бала",
                     "аба " * 16, "аба, аба, аба, аба, аба"]:
            with self.subTest(text=text):
                self.assertEqual(list(candidates(text)), [])

    def test_pictograms(self):
        clean = "алығ оолға адазының изі туза нимес"
        self.assertEqual(list(candidates("□ " + clean)), [clean])
        self.assertEqual(list(candidates("👩🏽‍💻 Аба🙂оол бала❤️!")), ["Аба оол бала!"])
        self.assertEqual(collect(["Аба оол бала."], [("csv", ["□ Аба оол бала🙂"])]), [])
