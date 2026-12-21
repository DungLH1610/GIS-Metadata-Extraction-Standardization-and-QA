"""Kiểm tra công cụ đo độc lập bằng dữ liệu tạm, không thay baseline."""

import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from osgeo import gdal, osr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import crosscheck_raster as raster
from src.extractors.raster import RasterMetadataExtractor


class TestRasterCrosscheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def create_raster(self, name, transform):
        path = self.root / (name + ".tif")
        ds = gdal.GetDriverByName("GTiff").Create(str(path), 2, 3, 1, gdal.GDT_Float32)
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(32648)
        ds.SetProjection(srs.ExportToWkt())
        if transform is not None:
            ds.SetGeoTransform(transform)
        ds.GetRasterBand(1).WriteArray(np.arange(6, dtype=np.float32).reshape(3, 2))
        ds = None
        return path

    def run_crosscheck(self, samples, records=None):
        with (
            patch.multiple(
                raster,
                RASTER_SAMPLES=samples,
                TOOL_JSON_FILES=[],
                RAW_LOGS_DIR=str(self.root / "logs"),
                CSV_OUT=str(self.root / "result.csv"),
                MD_OUT=str(self.root / "result.md"),
            ),
            patch.object(raster, "load_tool_raster_index", return_value=records or {}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            raster.main()
        with (self.root / "result.csv").open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    def test_affine_rotation_shear_identity_and_missing_match_real_gdalinfo(self):
        transforms = {
            "north": (100, 2, 0, 200, 0, -3),
            "rotation": (100, 0, -3, 200, 2, 0),
            "shear": (100, 2, 1, 200, 0.5, -3),
            "identity": (0, 1, 0, 0, 0, 1),
            "missing": None,
        }
        samples = [(name, str(self.create_raster(name, gt))) for name, gt in transforms.items()]
        rows = self.run_crosscheck(samples)
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertEqual(row["overall"], "KHỚP", row)
        reference = json.loads(
            (self.root / "logs/rotation_gdalinfo.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            raster._reference_spatial(reference),
            ((2.0, 3.0), {"xmin": 91.0, "xmax": 100.0, "ymin": 200.0, "ymax": 204.0}),
        )
        self.assertFalse(list(self.root.glob("*.aux.xml")))
        report = (self.root / "result.md").read_text(encoding="utf-8")
        self.assertNotIn("phủ đủ 3 tầng", report)
        self.assertIn("rotation", report)

    def test_wrong_resolution_and_extent_are_detected_independently(self):
        path = self.create_raster("rotated", (100, 0, -3, 200, 2, 0))
        record = RasterMetadataExtractor(str(path)).extract()
        record["statistics"]["pixel_resolution"] = [0, 0]
        record["extent"]["xmin"] = 100
        rows = self.run_crosscheck([("R", str(path))], {str(path).replace("\\", "/"): record})
        self.assertEqual(rows[0]["res_match"], "LỆCH")
        self.assertEqual(rows[0]["extent_match"], "LỆCH")

    def test_legacy_scalar_requires_square_pixels_and_bad_reference_is_rejected(self):
        self.assertTrue(raster.compare_resolution(2, (2, 2)))
        self.assertFalse(raster.compare_resolution(2, (2, 3)))
        self.assertTrue(raster.compare_resolution([2, 3], (2, 3)))
        for transform in ([0, 1], [0, 1, 0, 0, 0, float("nan")]):
            with self.assertRaises(ValueError):
                raster._reference_spatial({"geoTransform": transform, "size": [2, 3]})


if __name__ == "__main__":
    unittest.main()
