import unittest

from nllb_preprocess import finalize_training_csv, normalize_source_tables


class NormalizationTests(unittest.TestCase):
    def test_preprocessing_normalizes_punctuation(self):
        self.assertEqual(normalize_source_tables.preproc_data(' «Сӧс» — Ӱлӱс '), '"Сӧс" - Ӱлӱс')

    def test_finalization_preserves_quotes_and_dash(self):
        self.assertEqual(finalize_training_csv.preproc_data(' «Сӧс» — Ӱлӱс '), '«Сӧс» — Ӱлӱс')
