import unittest
import tempfile
import json

from pathlib import Path
from unittest.mock import patch
from backend.report import save_report


class TestReport(unittest.TestCase):

    def test_save_report(self):
        report = {
            "total_files": 1,
            "total_lines": 10
        }

        with tempfile.TemporaryDirectory() as temp:
            with patch("backend.report.REPORT_DIR", Path(temp)):
                file_path = save_report(report)

                self.assertTrue(file_path.exists())

                with open(file_path, encoding="utf-8") as file:
                    saved_data = json.load(file)

                self.assertEqual(saved_data, report)

    def test_empty_report(self):
        self.assertIsNone(save_report(None))


if __name__ == "__main__":
    unittest.main()
