import json
import os
import sys
import tempfile
import unittest

# Thêm thư mục gốc dự án vào đường dẫn để import được src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.cli import main as cli_main
from src.html_report_generator import HtmlReportGenerator
from src.raster_extractor import RasterMetadataExtractor
from src.raster_quality_checker import RasterQualityChecker


class TestRasterQualityChecker(unittest.TestCase):
    """Kiểm thử tự động 5 luật QA Raster (R01, RR01-RR04) và xử lý ngoại lệ."""

    QA_DIR = "tests/qa_raster_data"
    REAL_DEM = "tests/test_data/mo_ha_tu.tiff"
    VECTOR_FILE = "tests/test_data/test_1.gpkg"

    def test_01_pass_case_clean_dem_and_quality_schema(self):
        """Ca PASS: clean_dem.tif sạch 0% NoData và trả về đủ 7 khóa khối quality."""
        path = os.path.join(self.QA_DIR, "clean_dem.tif")
        res = RasterQualityChecker(path).check()

        expected_quality_keys = {
            "missing_crs",
            "empty_geometry_count",
            "invalid_geometry_count",
            "null_attributes_count",
            "duplicate_id_count",
            "missing_georeference",
            "checks",
        }
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["nodata_ratio"], 0.0)
        q = res["quality"]
        self.assertEqual(set(q.keys()), expected_quality_keys)
        self.assertFalse(q["missing_crs"])
        self.assertFalse(q["missing_georeference"])
        self.assertEqual(q["checks"], [])

    def test_02_pass_case_partial_nodata_info_only(self):
        """Ca PASS (INFO): 25% NoData vùng viền chỉ ghi RR03 (INFO), không báo FAIL."""
        path = os.path.join(self.QA_DIR, "raster_partial_nodata.tif")
        res = RasterQualityChecker(path).check()

        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["nodata_ratio"], 25.0)
        checks = res["quality"]["checks"]
        self.assertEqual(len(checks), 1)
        self.assertEqual(checks[0]["rule_id"], "RR03")
        self.assertEqual(checks[0]["status"], "INFO")

    def test_03_rule_r01_missing_crs(self):
        """Luật R01: Phát hiện thiếu hệ tọa độ (Missing CRS)."""
        path = os.path.join(self.QA_DIR, "raster_no_crs.tif")
        res = RasterQualityChecker(path).check()

        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(res["quality"]["missing_crs"])
        self.assertFalse(res["quality"]["missing_georeference"])
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("R01", rules)

    def test_04_rule_rr01_missing_georeference(self):
        """Luật RR01 (+ R01): Phát hiện ảnh thiếu cả Georeference lẫn CRS."""
        path = os.path.join(self.QA_DIR, "raster_no_georef.tif")
        res = RasterQualityChecker(path).check()

        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(res["quality"]["missing_crs"])
        self.assertTrue(res["quality"]["missing_georeference"])
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("R01", rules)
        self.assertIn("RR01", rules)

    def test_05_rule_rr02_abnormal_resolution(self):
        """Luật RR02: Phát hiện tỷ lệ độ phân giải X/Y bất thường."""
        path = os.path.join(self.QA_DIR, "raster_abnormal_res.tif")
        res = RasterQualityChecker(path).check()

        self.assertEqual(res["status"], "FAIL")
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("RR02", rules)

    def test_06_rule_rr03_all_nodata_error(self):
        """Luật RR03: Phát hiện ảnh 100% NoData ở mức ERROR."""
        path = os.path.join(self.QA_DIR, "raster_all_nodata.tif")
        res = RasterQualityChecker(path).check()

        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["nodata_ratio"], 100.0)
        checks = res["quality"]["checks"]
        self.assertTrue(
            any(c["rule_id"] == "RR03" and c["status"] == "ERROR" for c in checks)
        )

    def test_07_rule_rr04_constant_raster(self):
        """Luật RR04: Phát hiện ảnh phẳng bất thường (min == max)."""
        path = os.path.join(self.QA_DIR, "raster_constant.tif")
        res = RasterQualityChecker(path).check()

        self.assertEqual(res["status"], "FAIL")
        checks = res["quality"]["checks"]
        self.assertTrue(
            any(c["rule_id"] == "RR04" and c["status"] == "WARNING" for c in checks)
        )

    def test_08_real_dem_mo_ha_tu_pass_with_info(self):
        """Kiểm tra DEM thực tế mo_ha_tu.tiff bắt đúng NaN vùng viền (~32.85%) mức INFO."""
        if not os.path.isfile(self.REAL_DEM):
            self.skipTest(f"Chưa có tệp mẫu tại {self.REAL_DEM}")

        res = RasterQualityChecker(self.REAL_DEM).check()
        self.assertEqual(res["status"], "PASS")
        self.assertFalse(res["quality"]["missing_crs"])
        self.assertFalse(res["quality"]["missing_georeference"])
        self.assertAlmostEqual(res["nodata_ratio"], 32.85, delta=1.0)
        checks = res["quality"]["checks"]
        self.assertTrue(
            any(c["rule_id"] == "RR03" and c["status"] == "INFO" for c in checks)
        )

    def test_09_exceptions_apply_and_save_json(self):
        """Kiểm tra chống crash (B01, B02, tệp hỏng), apply_to_record và save_to_json."""
        # 1. Không tồn tại -> B01
        res_missing = RasterQualityChecker("tests/qa_raster_data/khong_ton_tai.tif").check()
        self.assertEqual(res_missing["quality"]["checks"][0]["rule_id"], "B01")
        self.assertEqual(res_missing["quality"]["checks"][0]["status"], "ERROR")

        # 2. Sai định dạng (.gpkg) -> B02
        if os.path.isfile(self.VECTOR_FILE):
            res_vec = RasterQualityChecker(self.VECTOR_FILE).check()
            self.assertEqual(res_vec["quality"]["checks"][0]["rule_id"], "B02")
            self.assertEqual(res_vec["quality"]["checks"][0]["status"], "UNSUPPORTED")

        # 3. Tệp .tif hỏng -> B01
        with tempfile.TemporaryDirectory() as tmp_dir:
            broken_tif = os.path.join(tmp_dir, "broken.tif")
            with open(broken_tif, "wb") as f:
                f.write(b"not a valid geotiff")
            res_broken = RasterQualityChecker(broken_tif).check()
            self.assertEqual(res_broken["quality"]["checks"][0]["rule_id"], "B01")
            self.assertEqual(res_broken["quality"]["checks"][0]["status"], "ERROR")

            # 4. apply_to_record & save_to_json
            sample_path = os.path.join(self.QA_DIR, "raster_constant.tif")
            raw_record = RasterMetadataExtractor(sample_path).extract()
            checker = RasterQualityChecker(sample_path)
            updated = checker.apply_to_record(raw_record)
            self.assertTrue(
                any(c["rule_id"] == "RR04" for c in updated["quality"]["checks"])
            )

            out_json = os.path.join(tmp_dir, "raster_qa.json")
            checker.save_to_json(out_json)
            self.assertTrue(os.path.isfile(out_json))
            with open(out_json, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            self.assertEqual(loaded["status"], "FAIL")


class TestHtmlReportGenerator(unittest.TestCase):
    """Kiểm thử tự động sinh báo cáo HTML tĩnh và tích hợp cờ --html trên CLI."""

    BATCH_DIR = "tests/batch_test_data"

    def test_10_generate_html_badges_and_escape(self):
        """Kiểm tra sinh HTML đủ nhãn trạng thái và thoát ký tự đặc biệt an toàn."""
        mock_report = {
            "schema_version": "1.0",
            "batch_summary": {
                "input_directory": "tests/mock",
                "generated_at": "2026-12-07T08:00:00",
                "total_files_scanned": 2,
                "total_records": 2,
                "vector_records": 1,
                "raster_records": 1,
                "error_records": 0,
                "unsupported_files": ["tests/mock/note.txt"],
            },
            "datasets": [
                {
                    "identification": {
                        "dataset_name": "<script>alert(1)</script>",
                        "layer_name": "pit_boundary",
                        "data_type": "vector",
                        "file_path": "tests/mock/pit.gpkg",
                        "file_format": "GeoPackage",
                        "provenance_type": "SYNTHETIC",
                    },
                    "spatial_reference": {"epsg_code": "EPSG:32648", "units": "meters"},
                    "schema": {"geometry_type": "Polygon", "fields": []},
                    "statistics": {"feature_count": 1},
                    "quality": {"checks": []},
                },
                {
                    "identification": {
                        "dataset_name": "dem_test",
                        "layer_name": None,
                        "data_type": "raster",
                        "file_path": "tests/mock/dem_test.tif",
                        "file_format": "GeoTIFF",
                        "provenance_type": "PUBLIC_ORIGINAL",
                    },
                    "spatial_reference": {"epsg_code": "EPSG:32648", "units": "meters"},
                    "schema": {"geometry_type": None, "fields": []},
                    "statistics": {
                        "raster_width": 20,
                        "raster_height": 20,
                        "band_count": 1,
                        "pixel_resolution": [10.0, 10.0],
                        "min_value": 100.0,
                        "max_value": 300.0,
                    },
                    "quality": {
                        "checks": [
                            {
                                "rule_id": "RR03",
                                "status": "INFO",
                                "message": "25% NoData",
                            }
                        ]
                    },
                },
            ],
        }

        html_out = HtmlReportGenerator.generate_html(mock_report)
        self.assertIn("<!DOCTYPE html>", html_out)
        self.assertIn("badge-pass", html_out)
        self.assertIn("badge-info", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)
        self.assertNotIn("<script>alert(1)</script>", html_out)
        self.assertIn("tests/mock/note.txt", html_out)

    def test_11_html_generator_exceptions(self):
        """Kiểm tra bắt ngoại lệ khi JSON thiếu, JSON hỏng hoặc đường dẫn HTML là thư mục."""
        with self.assertRaises(ValueError):
            HtmlReportGenerator.generate_html("not a dict")

        with self.assertRaises(FileNotFoundError):
            HtmlReportGenerator.generate_from_json_file(
                "tests/khong_ton_tai.json", "tests/output/out.html"
            )

        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_json = os.path.join(tmp_dir, "bad.json")
            with open(bad_json, "w", encoding="utf-8") as f:
                f.write("{broken json")

            with self.assertRaises(ValueError):
                HtmlReportGenerator.generate_from_json_file(
                    bad_json, os.path.join(tmp_dir, "out.html")
                )

            with self.assertRaises(IsADirectoryError):
                HtmlReportGenerator.save_html({"datasets": []}, tmp_dir)

    def test_12_cli_with_html_flag_creates_both_files(self):
        """Kiểm tra chạy CLI với --html trả về exit code 0 và sinh đủ JSON + HTML."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_json = os.path.join(tmp_dir, "batch.json")
            out_html = os.path.join(tmp_dir, "report.html")
            exit_code = cli_main(
                ["--input", self.BATCH_DIR, "--output", out_json, "--html", out_html]
            )

            self.assertEqual(exit_code, 0)
            self.assertTrue(os.path.isfile(out_json))
            self.assertTrue(os.path.isfile(out_html))
            with open(out_html, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Báo cáo Metadata", content)

    def test_13_cli_with_invalid_html_path_returns_exit_code_1(self):
        """Kiểm tra CLI không crash khi --html trỏ nhầm vào thư mục, trả về mã lỗi 1."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_json = os.path.join(tmp_dir, "batch.json")
            exit_code = cli_main(
                ["--input", self.BATCH_DIR, "--output", out_json, "--html", tmp_dir]
            )
            self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)