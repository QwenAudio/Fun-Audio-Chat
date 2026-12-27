import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from utils.compute_metrics_acebench import output_record_table_v1 as export_ace
from utils.compute_metrics_bfcl import output_record_table_v1 as export_bfcl


class ReportTextTests(unittest.TestCase):
    def test_utterance_and_raw_output_remain_literal_text(self):
        record = dict(index=1, dataset_key="demo", utterance="=2+3", valid_flag=True,
                      error_type="", error_reasons=[], ground_truth_result=[],
                      model_predict_result=[], model_predict_raw="=5")
        for export in (export_ace, export_bfcl):
            with self.subTest(export=export.__module__), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "report.xlsx"
                export([record], str(path))
                with ZipFile(path) as book:
                    sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
                    strings = ET.fromstring(book.read("xl/sharedStrings.xml"))
                for address, expected in [("C2", "=2+3"), ("F2", "=5")]:
                    cell = sheet.find(f".//{{*}}c[@r='{address}']")
                    self.assertEqual(cell.get("t"), "s")
                    self.assertEqual("".join(strings[int(cell.findtext("{*}v"))].itertext()), expected)
                self.assertEqual(sheet.find(".//{*}c[@r='G2']/{*}v").text, "1")
