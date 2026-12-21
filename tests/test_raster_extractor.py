import os
import sys
import unittest

# Thêm thư mục gốc dự án vào đường dẫn để import được src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.extractors.raster import RasterMetadataExtractor


class TestRasterMetadataExtractor(unittest.TestCase):
    """Kiểm thử tự động đối chiếu RasterMetadataExtractor với Ground Truth."""

    DEM_FILE = "tests/test_data/dem_khu_mo.tif"
    HATU_FILE = "tests/test_data/mo_ha_tu.tiff"
    CORRUPT_FILE = "tests/test_data/corrupt.tif"
    VECTOR_FILE = "tests/test_data/Synthetic_OpenPit_v1.gpkg"

    def test_01_schema_keys_complete(self):
        """Kiểm tra đầu ra Raster có đủ 6 khối chuẩn + schema_version."""
        record = RasterMetadataExtractor(self.DEM_FILE).extract()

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
        self.assertIsNone(record["identification"]["layer_name"])
        self.assertIsNone(record["schema"]["geometry_type"])
        self.assertIsNone(record["statistics"]["feature_count"])

    def test_02_dem_khu_mo_matches_ground_truth(self):
        """Đối chiếu 100% thông số tệp dem_khu_mo.tif với Ground Truth (exact)."""
        meta = RasterMetadataExtractor(self.DEM_FILE).extract()

        # 1. Định dạng & CRS
        self.assertEqual(meta["identification"]["file_format"], "GTiff")
        self.assertEqual(meta["spatial_reference"]["epsg_code"], "EPSG:3857")
        self.assertTrue(meta["spatial_reference"]["is_projected"])

        # 2. Kích thước, số band & độ phân giải [res_x, res_y] dương
        stats = meta["statistics"]
        self.assertEqual(stats["raster_width"], 4269)
        self.assertEqual(stats["raster_height"], 3113)
        self.assertEqual(stats["band_count"], 1)
        self.assertEqual(stats["pixel_resolution"], [90.0, 89.9958])
        self.assertIsNone(stats["nodata_value"])

        # 3. Min / Max exact (tính bằng ComputeRasterMinMax(False))
        self.assertAlmostEqual(stats["min_value"], 15.0, places=2)
        self.assertAlmostEqual(stats["max_value"], 4338.0, places=2)

        # 4. Phạm vi không gian (Extent)
        ext = meta["extent"]
        self.assertAlmostEqual(ext["xmin"], -13442488.3428, places=2)
        self.assertAlmostEqual(ext["ymin"], 4388214.6777, places=2)
        self.assertAlmostEqual(ext["xmax"], -13058278.3428, places=2)
        self.assertAlmostEqual(ext["ymax"], 4668371.5775, places=2)

        # 5. Chất lượng không báo lỗi
        self.assertFalse(meta["quality"]["missing_crs"])
        self.assertFalse(meta["quality"]["missing_georeference"])
        self.assertEqual(meta["quality"]["checks"], [])

    def test_03_mo_ha_tu_matches_ground_truth(self):
        """Đối chiếu thông số tệp DEM thực tế mo_ha_tu.tiff."""
        if not os.path.isfile(self.HATU_FILE):
            self.skipTest(f"Chưa có tệp mẫu tại {self.HATU_FILE}")

        meta = RasterMetadataExtractor(self.HATU_FILE).extract()

        self.assertEqual(meta["identification"]["file_format"], "GTiff")
        self.assertEqual(meta["spatial_reference"]["epsg_code"], "EPSG:32648")
        self.assertTrue(meta["spatial_reference"]["is_projected"])

        stats = meta["statistics"]
        self.assertEqual(stats["raster_width"], 2348)
        self.assertEqual(stats["raster_height"], 2500)
        self.assertEqual(stats["band_count"], 1)
        self.assertEqual(stats["pixel_resolution"], [1.7717, 1.7829])
        self.assertIsNone(stats["nodata_value"])
        self.assertIsNotNone(stats["min_value"])
        self.assertIsNotNone(stats["max_value"])
        self.assertLess(stats["min_value"], stats["max_value"])

        ext = meta["extent"]
        self.assertAlmostEqual(ext["xmin"], 721700.8688, places=2)
        self.assertAlmostEqual(ext["ymin"], 2320315.0245, places=2)
        self.assertAlmostEqual(ext["xmax"], 725860.7349, places=2)
        self.assertAlmostEqual(ext["ymax"], 2324772.2495, places=2)

    def test_04_exception_missing_file_no_crash(self):
        """Kiểm tra không crash khi truyền đường dẫn không tồn tại (luật B01)."""
        meta = RasterMetadataExtractor("tests/test_data/khong_ton_tai.tif").extract()
        checks = meta["quality"]["checks"]
        self.assertEqual(checks[0]["rule_id"], "B01")
        self.assertEqual(checks[0]["status"], "ERROR")

    def test_05_exception_unsupported_format_no_crash(self):
        """Kiểm tra không crash khi truyền định dạng không hỗ trợ (luật B02)."""
        meta = RasterMetadataExtractor(self.VECTOR_FILE).extract()
        checks = meta["quality"]["checks"]
        self.assertEqual(checks[0]["rule_id"], "B02")
        self.assertEqual(checks[0]["status"], "UNSUPPORTED")

    def test_06_exception_corrupt_file_no_crash(self):
        """Kiểm tra không crash khi truyền tệp .tif bị hỏng (luật B01)."""
        if not os.path.isfile(self.CORRUPT_FILE):
            self.skipTest(f"Chưa có tệp hỏng tại {self.CORRUPT_FILE}")

        meta = RasterMetadataExtractor(self.CORRUPT_FILE).extract()
        checks = meta["quality"]["checks"]
        self.assertEqual(checks[0]["rule_id"], "B01")
        self.assertEqual(checks[0]["status"], "ERROR")


if __name__ == "__main__":
    unittest.main(verbosity=2)
