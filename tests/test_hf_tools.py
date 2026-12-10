import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pandas as pd

from external_datasets.align_flores_translations import align_flores_translations


class HuggingFaceToolTests(unittest.TestCase):
    def test_alignment_uses_ids_and_preserves_khakas_order(self):
        kjh = pd.DataFrame({"id": [2, 1], "text": ["Сӧс", "Аал"]})
        ru = pd.DataFrame({"id": [1, 2], "text": ["Село", "Слово"]})
        aligned = align_flores_translations(kjh, ru)
        self.assertEqual(aligned.to_dict("records"), [
            {"id": 2, "kjh": "Сӧс", "ru": "Слово"},
            {"id": 1, "kjh": "Аал", "ru": "Село"},
        ])
        with self.assertRaises(ValueError):
            align_flores_translations(kjh, ru.iloc[:1])

    def test_publish_preview_works_offline_without_push(self):
        script = Path(__file__).resolve().parents[1] / "collect" / "publish_csv_to_hf.py"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.csv"
            source.write_text("kjh,ru\nСӧс,слово\n", encoding="utf-8")
            env = {**os.environ, "HF_HUB_OFFLINE": "1", "HF_DATASETS_OFFLINE": "1"}
            result = subprocess.run(
                [sys.executable, "-B", str(script), str(source), "--repo", "example/fixture", "--split", "train"],
                env=env, capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ничего не опубликовано", result.stdout)
