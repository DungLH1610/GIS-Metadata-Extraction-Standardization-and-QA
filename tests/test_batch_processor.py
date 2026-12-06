import json
import os
import sys
import tempfile
import unittest

# Thêm thư mục gốc dự án vào đường dẫn để import được src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.batch_processor import BatchMetadataProcessor
from src.cli import main as cli_main
from src.normalizer import MetadataNormalizer


class TestWeek5BatchAndCLI(unittest.TestCase):
    """Kiểm thử tự động cho MetadataNormalizer, BatchMetadataProcessor và CLI."""

    BATCH_DIR = "tests/batch_test_data"

    def test_01_normalizer_standardizes_fields_and_sanitizes_nan(self):
        """Kiểm tra chuẩn hóa định dạng, đơn vị, hình học, đường dẫn và làm sạch NaN/Inf."""
        raw = {
            "identification": {
                "file_format": "ESRI Shapefile",
                "file_path": r"tests\batch_test_data\test_mine.shp",
            },
            "spatial_reference": {"units": "metre"},
            "schema": {"geometry_type": "Line String"},
            "extent": {
                "xmin": float("inf"),
                "ymin": float("-inf"),
                "xmax": 100.0,
                "ymax": 200.0,
            },
            "statistics": {"min_value": float("nan"), "max_value": 50.0},
        }
        norm = MetadataNormalizer.normalize(raw, data_type="vector")

        self.assertEqual(norm["identification"]["data_type"], "vector")
        self.assertEqual(norm["identification"]["file_format"], "Shapefile")
        self.assertEqual(
            norm["identification"]["file_path"], "tests/batch_test_data/test_mine.shp"
        )
        self.assertEqual(norm["spatial_reference"]["units"], "meters")
        self.assertEqual(norm["schema"]["geometry_type"], "LineString")
        self.assertIsNone(norm["extent"]["xmin"])
        self.assertIsNone(norm["extent"]["ymin"])
        self.assertIsNone(norm["statistics"]["min_value"])
        self.assertEqual(norm["statistics"]["max_value"], 50.0)

    def test_02_batch_scans_all_formats_and_ignores_sidecars(self):
        """Kiểm tra quét đệ quy đủ 4 định dạng, bỏ qua tệp phụ SHP và tách tệp nhiễu."""
        report = BatchMetadataProcessor(self.BATCH_DIR).run()
        summary = report["batch_summary"]
        datasets = report["datasets"]

        # 1. Cấu trúc tổng hợp đúng chuẩn
        self.assertEqual(report["schema_version"], "1.0")
        self.assertEqual(
            summary["total_records"],
            summary["vector_records"] + summary["raster_records"] + summary["error_records"],
        )

        # 2. Đọc được đủ 4 định dạng chuẩn hóa
        formats_found = {
            d["identification"]["file_format"]
            for d in datasets
            if not d["quality"]["checks"]
        }
        for expected_fmt in ("GeoPackage", "Shapefile", "GeoJSON", "GeoTIFF"):
            self.assertIn(expected_fmt, formats_found)

        # 3. Tệp nhiễu ghi_chu.txt nằm trong unsupported_files, tệp phụ SHP bị bỏ qua
        unsupported = summary["unsupported_files"]
        self.assertTrue(any(p.endswith("ghi_chu.txt") for p in unsupported))
        for sidecar_ext in (".shx", ".dbf", ".prj", ".cpg"):
            self.assertFalse(
                any(p.endswith(sidecar_ext) for p in unsupported),
                f"Tệp phụ {sidecar_ext} không được phép lọt vào unsupported_files",
            )

    def test_03_batch_crash_isolation_on_corrupt_file(self):
        """Kiểm tra cô lập lỗi 100%: corrupt.tif báo B01 (ERROR), các tệp khác vẫn chạy xong."""
        report = BatchMetadataProcessor(self.BATCH_DIR).run()
        summary = report["batch_summary"]

        self.assertGreaterEqual(summary["error_records"], 1)
        self.assertGreaterEqual(summary["vector_records"], 1)
        self.assertGreaterEqual(summary["raster_records"], 1)

        corrupt_records = [
            d
            for d in report["datasets"]
            if d["identification"]["file_path"].endswith("corrupt.tif")
        ]
        self.assertEqual(len(corrupt_records), 1)
        checks = corrupt_records[0]["quality"]["checks"]
        self.assertEqual(checks[0]["rule_id"], "B01")
        self.assertEqual(checks[0]["status"], "ERROR")

    def test_04_batch_empty_directory_returns_valid_report(self):
        """Kiểm tra thư mục rỗng vẫn trả về báo cáo hợp lệ với 0 bản ghi."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            report = BatchMetadataProcessor(tmp_dir).run()
            summary = report["batch_summary"]
            self.assertEqual(summary["total_files_scanned"], 0)
            self.assertEqual(summary["total_records"], 0)
            self.assertEqual(report["datasets"], [])

    def test_05_batch_missing_directory_raises_error(self):
        """Kiểm tra thư mục không tồn tại ném đúng ngoại lệ FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            BatchMetadataProcessor("tests/thu_muc_khong_ton_tai").run()

    def test_06_cli_success_creates_valid_json(self):
        """Kiểm tra chạy CLI thành công trả về exit code 0 và sinh tệp JSON đọc lại được."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_file = os.path.join(tmp_dir, "cli_result.json")
            exit_code = cli_main(["--input", self.BATCH_DIR, "--output", out_file])

            self.assertEqual(exit_code, 0)
            self.assertTrue(os.path.isfile(out_file))

            with open(out_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            self.assertIn("batch_summary", loaded)
            self.assertIn("datasets", loaded)

    def test_07_cli_invalid_input_returns_exit_code_1(self):
        """Kiểm tra CLI không crash khi truyền thư mục sai, trả về mã lỗi 1."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_file = os.path.join(tmp_dir, "err.json")
            exit_code = cli_main(
                ["--input", "tests/thu_muc_ao", "--output", out_file]
            )
            self.assertEqual(exit_code, 1)
            self.assertFalse(os.path.exists(out_file))


if __name__ == "__main__":
    unittest.main(verbosity=2)