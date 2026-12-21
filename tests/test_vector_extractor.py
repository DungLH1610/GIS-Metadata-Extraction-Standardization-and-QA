import os
import sys
import unittest

# Thêm thư mục gốc dự án vào đường dẫn để import được src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.extractors.vector import VectorMetadataExtractor


class TestVectorMetadataExtractor(unittest.TestCase):
    """Kiểm thử tự động đối chiếu VectorMetadataExtractor với Ground Truth."""

    GPKG_FILE = "tests/test_data/test_1.gpkg"
    SHP_FILE = "tests/test_data/test_mine.shp"
    GEOJSON_FILE = "tests/test_data/test_holes.geojson"

    def test_01_schema_keys_complete(self):
        """Kiểm tra đầu ra có đủ 6 khối chuẩn + schema_version."""
        results = VectorMetadataExtractor(self.GPKG_FILE).extract()
        self.assertGreaterEqual(len(results), 1)
        record = results[0]

        expected_root_keys = {
            "schema_version",
            "identification",
            "spatial_reference",
            "extent",
            "schema",
            "statistics",
            "quality",
        }
        self.assertEqual(set(record.keys()), expected_root_keys)

    def test_02_mine_boundary_matches_ground_truth(self):
        """Đối chiếu 100% thông số lớp mine_boundary với ground_truth.md."""
        results = VectorMetadataExtractor(self.GPKG_FILE).extract()
        mine_layers = [
            r for r in results if r["identification"]["layer_name"] == "mine_boundary"
        ]
        self.assertEqual(len(mine_layers), 1, "Không tìm thấy lớp mine_boundary")
        meta = mine_layers[0]

        # 1. Định dạng & CRS
        self.assertEqual(meta["identification"]["file_format"], "GPKG")
        self.assertEqual(meta["spatial_reference"]["epsg_code"], "EPSG:32648")
        self.assertTrue(meta["spatial_reference"]["is_projected"])

        # 2. Hình học & số đối tượng
        self.assertEqual(meta["schema"]["geometry_type"], "Polygon")
        self.assertFalse(meta["schema"]["has_z"])
        self.assertEqual(meta["statistics"]["feature_count"], 1)

        # 3. Phạm vi không gian (Extent) - dùng assertAlmostEqual tránh sai số số thực
        self.assertAlmostEqual(meta["extent"]["xmin"], -6459903.5, places=1)
        self.assertAlmostEqual(meta["extent"]["ymin"], 16666120.0, places=1)
        self.assertAlmostEqual(meta["extent"]["xmax"], -1671740.5, places=1)
        self.assertAlmostEqual(meta["extent"]["ymax"], 20988880.0, places=1)

        # 4. Trường thuộc tính (OGR trả về các cột thuộc tính không gồm cột khóa fid)
        field_names = [f["name"] for f in meta["schema"]["fields"]]
        self.assertIn("ten_mo", field_names)

        # 5. Chất lượng không báo lỗi
        self.assertFalse(meta["quality"]["missing_crs"])
        self.assertEqual(meta["quality"]["checks"], [])

    def test_03_all_three_vector_formats(self):
        """Kiểm tra đọc thành công cả 3 định dạng bắt buộc: .gpkg, .shp, .geojson."""
        for path in (self.GPKG_FILE, self.SHP_FILE, self.GEOJSON_FILE):
            if not os.path.isfile(path):
                self.skipTest(f"Chưa có tệp mẫu tại {path}")
            results = VectorMetadataExtractor(path).extract()
            self.assertGreaterEqual(len(results), 1)
            self.assertIsNotNone(results[0]["schema"]["geometry_type"])
            self.assertIsNotNone(results[0]["statistics"]["feature_count"])

    def test_04_exception_missing_file_no_crash(self):
        """Kiểm tra không crash khi truyền đường dẫn không tồn tại (luật B01)."""
        results = VectorMetadataExtractor("tests/test_data/khong_ton_tai.gpkg").extract()
        self.assertEqual(len(results), 1)
        checks = results[0]["quality"]["checks"]
        self.assertEqual(checks[0]["rule_id"], "B01")
        self.assertEqual(checks[0]["status"], "ERROR")

    def test_05_exception_unsupported_format_no_crash(self):
        """Kiểm tra không crash khi truyền định dạng không hỗ trợ (luật B02)."""
        results = VectorMetadataExtractor("metadata_schema_template.json").extract()
        self.assertEqual(len(results), 1)
        checks = results[0]["quality"]["checks"]
        self.assertEqual(checks[0]["rule_id"], "B02")
        self.assertEqual(checks[0]["status"], "UNSUPPORTED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
