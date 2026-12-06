import json
import os
import sys
import tempfile
import unittest

# Thêm thư mục gốc dự án vào đường dẫn để import được src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_extractor import VectorMetadataExtractor
from src.vector_quality_checker import VectorQualityChecker


class TestVectorQualityChecker(unittest.TestCase):
    """Kiểm thử tự động toàn bộ 7 luật QA Vector (R01, RV01-RV06) và ngoại lệ."""

    CLEAN_GPKG = "tests/test_data/test_1.gpkg"
    QA_DIR = "tests/qa_vector_data"
    RASTER_FILE = "tests/test_data/dem_khu_mo.tif"

    def test_01_pass_case_clean_gpkg_and_quality_schema(self):
        """Ca PASS: Toàn bộ các lớp trong test_1.gpkg đều PASS và đủ 7 khóa khối quality."""
        results = VectorQualityChecker(self.CLEAN_GPKG).check()
        self.assertGreaterEqual(len(results), 1)

        expected_quality_keys = {
            "missing_crs",
            "empty_geometry_count",
            "invalid_geometry_count",
            "null_attributes_count",
            "duplicate_id_count",
            "missing_georeference",
            "checks",
        }
        for item in results:
            self.assertEqual(item["status"], "PASS")
            q = item["quality"]
            self.assertEqual(set(q.keys()), expected_quality_keys)
            self.assertFalse(q["missing_crs"])
            self.assertEqual(q["empty_geometry_count"], 0)
            self.assertEqual(q["invalid_geometry_count"], 0)
            self.assertEqual(q["null_attributes_count"], 0)
            self.assertEqual(q["duplicate_id_count"], 0)
            self.assertFalse(q["missing_georeference"])
            self.assertEqual(q["checks"], [])

    def test_02_rule_r01_missing_crs(self):
        """Luật R01: Phát hiện thiếu hệ tọa độ (Missing CRS)."""
        path = os.path.join(self.QA_DIR, "missing_crs.gpkg")
        res = VectorQualityChecker(path).check()[0]
        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(res["quality"]["missing_crs"])
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("R01", rules)

    def test_03_rule_rv01_empty_geometry(self):
        """Luật RV01: Đếm chính xác 1 đối tượng có hình học rỗng."""
        path = os.path.join(self.QA_DIR, "empty_geometry.gpkg")
        res = VectorQualityChecker(path).check()[0]
        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["quality"]["empty_geometry_count"], 1)
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("RV01", rules)

    def test_04_rule_rv02_invalid_geometry(self):
        """Luật RV02: Đếm chính xác 1 đa giác tự cắt (Invalid Geometry)."""
        path = os.path.join(self.QA_DIR, "invalid_polygon.gpkg")
        res = VectorQualityChecker(path).check()[0]
        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["quality"]["invalid_geometry_count"], 1)
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("RV02", rules)

    def test_05_rule_rv03_mixed_and_unexpected_geometry(self):
        """Luật RV03: Phát hiện lớp trộn lẫn hình học (Mixed Geometry) và sai kiểu kỳ vọng."""
        mixed_path = os.path.join(self.QA_DIR, "mixed_geometry.geojson")
        res_mixed = VectorQualityChecker(mixed_path).check()[0]
        self.assertEqual(res_mixed["status"], "FAIL")
        self.assertIn("RV03", [c["rule_id"] for c in res_mixed["quality"]["checks"]])

        # Kiểm tra thêm trường hợp kiểu hình học không khớp kỳ vọng (Point nhưng kỳ vọng Polygon)
        empty_path = os.path.join(self.QA_DIR, "empty_geometry.gpkg")
        res_unexpected = VectorQualityChecker(
            empty_path, expected_geom_type="POLYGON"
        ).check()[0]
        self.assertIn("RV03", [c["rule_id"] for c in res_unexpected["quality"]["checks"]])

    def test_06_rule_rv04_null_attributes(self):
        """Luật RV04: Đếm chính xác 2 giá trị NULL ở các trường bắt buộc."""
        path = os.path.join(self.QA_DIR, "null_attributes.gpkg")
        res = VectorQualityChecker(
            path, required_fields=["road_id", "status"]
        ).check()[0]
        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["quality"]["null_attributes_count"], 2)
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("RV04", rules)

    def test_07_rule_rv05_duplicate_id(self):
        """Luật RV05: Đếm chính xác 1 bản ghi trùng lặp khóa hole_id."""
        path = os.path.join(self.QA_DIR, "duplicate_id.gpkg")
        res = VectorQualityChecker(path, id_field="hole_id").check()[0]
        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["quality"]["duplicate_id_count"], 1)
        rules = [c["rule_id"] for c in res["quality"]["checks"]]
        self.assertIn("RV05", rules)

    def test_08_rule_rv06_missing_shapefile_sidecars(self):
        """Luật RV06: Phát hiện Shapefile thiếu tệp phụ bắt buộc (.shx, .dbf) mà không crash."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            fake_shp = os.path.join(tmp_dir, "orphan.shp")
            with open(fake_shp, "wb") as f:
                f.write(b"fake shapefile bytes")

            res = VectorQualityChecker(fake_shp).check()[0]
            self.assertEqual(res["status"], "FAIL")
            checks = res["quality"]["checks"]
            self.assertEqual(checks[0]["rule_id"], "RV06")
            self.assertEqual(checks[0]["status"], "ERROR")

    def test_09_exceptions_missing_unsupported_and_corrupt_no_crash(self):
        """Kiểm tra chống crash khi tệp không tồn tại (B01), sai định dạng (B02) và tệp hỏng (B01)."""
        # 1. Không tồn tại -> B01
        res_missing = VectorQualityChecker("tests/qa_vector_data/khong_ton_tai.gpkg").check()[0]
        self.assertEqual(res_missing["quality"]["checks"][0]["rule_id"], "B01")

        # 2. Sai định dạng (Raster .tif) -> B02
        if os.path.isfile(self.RASTER_FILE):
            res_raster = VectorQualityChecker(self.RASTER_FILE).check()[0]
            self.assertEqual(res_raster["quality"]["checks"][0]["rule_id"], "B02")
            self.assertEqual(res_raster["quality"]["checks"][0]["status"], "UNSUPPORTED")

        # 3. Tệp GeoJSON hỏng cấu trúc -> B01
        with tempfile.TemporaryDirectory() as tmp_dir:
            broken_geojson = os.path.join(tmp_dir, "broken.geojson")
            with open(broken_geojson, "w", encoding="utf-8") as f:
                f.write("{invalid json content")
            res_broken = VectorQualityChecker(broken_geojson).check()[0]
            self.assertEqual(res_broken["quality"]["checks"][0]["rule_id"], "B01")
            self.assertEqual(res_broken["quality"]["checks"][0]["status"], "ERROR")

    def test_10_apply_to_records_and_save_to_json(self):
        """Kiểm tra gắn khối quality vào bản ghi metadata và xuất tệp JSON hợp lệ."""
        path = os.path.join(self.QA_DIR, "null_attributes.gpkg")
        raw_records = VectorMetadataExtractor(path).extract()
        checker = VectorQualityChecker(path, required_fields=["road_id", "status"])
        updated = checker.apply_to_records(raw_records)

        self.assertEqual(updated[0]["quality"]["null_attributes_count"], 2)
        self.assertEqual(updated[0]["quality"]["checks"][0]["rule_id"], "RV04")

        with tempfile.TemporaryDirectory() as tmp_dir:
            out_json = os.path.join(tmp_dir, "qa_out.json")
            checker.save_to_json(out_json)
            self.assertTrue(os.path.isfile(out_json))
            with open(out_json, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            self.assertEqual(loaded[0]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main(verbosity=2)