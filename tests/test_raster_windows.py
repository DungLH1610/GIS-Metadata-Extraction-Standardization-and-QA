"""Kiểm tra QA raster nhiều cửa sổ, biên ảnh và lỗi đọc giữa chừng."""

import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from osgeo import gdal, osr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.quality.raster import RasterQualityChecker


class ArrayBand:
    """Band trong bộ nhớ để quan sát phạm vi đọc, không mô phỏng luật QA."""

    def __init__(self, values, nodata=None):
        self.values = values
        self.nodata = nodata
        self.windows = []

    def GetNoDataValue(self):
        return self.nodata

    def ReadAsArray(self, x, y, cols, rows):
        self.windows.append((x, y, cols, rows))
        return self.values[y : y + rows, x : x + cols].copy()


class TestRasterWindows(unittest.TestCase):
    def setUp(self):
        self.checker = RasterQualityChecker("sample.tif")

    def scan(self, values, nodata=None):
        checks = []
        band = ArrayBand(values, nodata)
        ratio = self.checker._check_band(band, values.shape[1], values.shape[0], checks)
        return ratio, checks, band

    def test_windows_cover_edges_once_with_bounded_arrays(self):
        values = np.arange(517 * 1025, dtype=np.int32).reshape(517, 1025)
        ratio, checks, band = self.scan(values)
        self.assertEqual((ratio, checks), (0.0, []))
        coverage = np.zeros(values.shape, dtype=np.uint8)
        self.assertGreater(len(band.windows), 1)
        for x, y, cols, rows in band.windows:
            self.assertLessEqual(cols * rows, 512 * 512)
            coverage[y : y + rows, x : x + cols] += 1
        np.testing.assert_array_equal(coverage, np.ones(values.shape, dtype=np.uint8))

    def test_pixel_types_match_whole_array_helper(self):
        base = np.arange(517 * 513).reshape(517, 513)
        cases = [
            (base.astype(np.int16), -9999),
            (base.astype(np.uint64) + 2**63, None),
            (base.astype(np.float32), -9999),
            (base.astype(np.float64), np.nan),
            (base.astype(np.float64), None),
            (base.astype(np.float64), np.inf),
            (base.astype(np.complex128) + 2j, None),
            (np.zeros(base.shape), None),
            (np.full(base.shape, -0.0), None),
        ]
        for values, nodata in cases:
            with self.subTest(dtype=values.dtype, nodata=nodata), warnings.catch_warnings():
                warnings.simplefilter("ignore", np.exceptions.ComplexWarning)
                if nodata is not None:
                    values[::11, ::7] = nodata
                if np.issubdtype(values.dtype, np.floating):
                    values[::17, ::13] = np.nan
                    values[-1, -1] = -np.inf
                expected_checks = []
                expected_ratio = self.checker._check_pixels(values, nodata, expected_checks)
                ratio, checks, _ = self.scan(values, nodata)
                self.assertEqual((ratio, checks), (expected_ratio, expected_checks))

    def test_flatness_uses_all_valid_pixels_across_windows(self):
        values = np.ones((513, 513), dtype=np.float32)
        values[-1, -1] = 2
        self.assertEqual(self.scan(values)[:2], (0.0, []))
        values[:] = -9999
        values[-1, -1] = 7
        ratio, checks, _ = self.scan(values, -9999)
        self.assertEqual(ratio, 100.0)
        self.assertEqual(
            [(c["rule_id"], c["status"]) for c in checks],
            [("RR03", "WARNING"), ("RR04", "WARNING")],
        )
        self.assertIn("7.0", checks[-1]["message"])

    def test_thresholds_use_global_counts_before_rounding(self):
        size = 513 * 517
        for count, severity in [
            (int(size * 0.9), "INFO"),
            (int(size * 0.9) + 1, "WARNING"),
            (size - 1, "WARNING"),
            (size, "ERROR"),
        ]:
            with self.subTest(count=count):
                values = np.arange(size, dtype=np.float64)
                values[:count] = np.nan
                ratio, checks, _ = self.scan(values.reshape(513, 517), None)
                self.assertEqual(ratio, round(count / size * 100, 2))
                self.assertEqual(checks[0]["status"], severity)
        self.checker.nodata_warning_threshold = 25.0
        values = np.ones((512, 1024), dtype=np.int16)
        values[:128, :] = -1
        ratio, checks, _ = self.scan(values, -1)
        self.assertEqual((ratio, checks[0]["status"]), (25.0, "WARNING"))

    def test_late_read_failure_discards_partial_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.tif"
            path.touch()
            checker = RasterQualityChecker(str(path))
            for failure in [None, np.array([]), np.ones((1, 1)), RuntimeError("read failed")]:
                with self.subTest(failure=type(failure).__name__):
                    band = ArrayBand(np.ones((512, 1024)), -9999)
                    ds = SimpleNamespace(
                        RasterXSize=1024,
                        RasterYSize=512,
                        RasterCount=1,
                        GetRasterBand=lambda _: band,
                    )
                    with (
                        patch.object(
                            band, "ReadAsArray", side_effect=[np.full((512, 512), -9999), failure]
                        ),
                        patch.object(checker, "_check_spatial", return_value=(False, False)),
                        patch("src.quality.raster.gdal.Open", return_value=ds),
                    ):
                        result = checker.check()
                    self.assertEqual(result["status"], "FAIL")
                    self.assertIsNone(result["nodata_ratio"])
                    self.assertEqual([c["rule_id"] for c in result["quality"]["checks"]], ["B01"])

    def test_geotiff_layouts_and_band_one_match(self):
        values = np.arange(513 * 517, dtype=np.float32).reshape(513, 517)
        values[::3, ::5] = -9999
        values[-1, -1] = np.nan
        expected_checks = []
        expected_ratio = self.checker._check_pixels(values, -9999, expected_checks)
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(32648)
        with tempfile.TemporaryDirectory() as tmp:
            for name, options in [
                ("striped", []),
                ("tiled", ["TILED=YES", "COMPRESS=DEFLATE", "BLOCKXSIZE=256", "BLOCKYSIZE=256"]),
            ]:
                with self.subTest(layout=name):
                    path = Path(tmp) / f"{name}.tif"
                    ds = gdal.GetDriverByName("GTiff").Create(
                        str(path), 517, 513, 2, gdal.GDT_Float32, options
                    )
                    ds.SetGeoTransform((100, 2, 0, 200, 0, -2))
                    ds.SetProjection(srs.ExportToWkt())
                    band = ds.GetRasterBand(1)
                    band.SetNoDataValue(-9999)
                    band.WriteArray(values)
                    band = ds.GetRasterBand(2)
                    band.Fill(-9999)
                    band = ds = None
                    result = RasterQualityChecker(str(path)).check()
                    self.assertEqual(result["nodata_ratio"], expected_ratio)
                    self.assertEqual(result["quality"]["checks"], expected_checks)
                    self.assertEqual(result["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
