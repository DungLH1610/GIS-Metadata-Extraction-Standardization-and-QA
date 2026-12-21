"""Ca hồi quy CR-01–CR-07; mọi dữ liệu sinh trong thư mục tạm."""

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
from osgeo import gdal, ogr, osr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import evaluate_error_cases as evaluator
from src.batch_processor import BatchMetadataProcessor
from src.extractors.raster import RasterMetadataExtractor
from src.extractors.vector import VectorMetadataExtractor
from src.quality.raster import RasterQualityChecker
from src.quality.vector import VectorQualityChecker


class TestQualityRegressions(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.srs = osr.SpatialReference()
        self.srs.ImportFromEPSG(32648)

    def raster(self, values=None, transform=(100, 2, 0, 200, 0, -2), crs=True):
        values = np.arange(6, dtype=np.float32).reshape(3, 2) if values is None else values
        path = self.root / "sample.tif"
        ds = gdal.GetDriverByName("GTiff").Create(
            str(path), values.shape[1], values.shape[0], 1, gdal.GDT_Float32
        )
        if transform is not None:
            ds.SetGeoTransform(transform)
        if crs:
            ds.SetProjection(self.srs.ExportToWkt())
        band = ds.GetRasterBand(1)
        band.SetNoDataValue(-9999)
        band.WriteArray(values)
        band = ds = None
        return str(path)

    def vector(self, layer_name="haul_roads", crs=True, empty=False):
        path = self.root / ("sample.gpkg" if crs else "sample.shp")
        driver = ogr.GetDriverByName("GPKG" if crs else "ESRI Shapefile")
        ds = driver.CreateDataSource(str(path))
        layer = ds.CreateLayer(layer_name, self.srs if crs else None, ogr.wkbLineString)
        if not empty:
            feat = ogr.Feature(layer.GetLayerDefn())
            feat.SetGeometry(ogr.CreateGeometryFromWkt("LINESTRING (100 100, 110 110)"))
            layer.CreateFeature(feat)
            feat = None
        layer = ds = None
        return str(path)

    def test_file_failure_reaches_every_vector_record(self):
        checker = VectorQualityChecker("missing.gpkg")
        records = [
            {"identification": {"layer_name": name}, "quality": {"checks": []}}
            for name in ["a", "b"]
        ]
        failure = checker._build_error_result("B01", "ERROR", "Không đọc được")
        with patch.object(checker, "check", return_value=[failure]):
            self.assertIs(checker.apply_to_records(records), records)
        for rec in records:
            self.assertEqual(rec["quality"]["checks"][0]["rule_id"], "B01")
        records[0]["quality"]["checks"].clear()
        self.assertEqual(len(records[1]["quality"]["checks"]), 1)

    def test_batch_counts_vector_qa_file_failure(self):
        path = self.vector("roads")
        failure = VectorQualityChecker(path)._build_error_result("B01", "ERROR", "Lỗi mở lại tệp")
        with patch.object(VectorQualityChecker, "check", return_value=[failure]):
            report = BatchMetadataProcessor(str(self.root)).run()
        self.assertEqual(report["batch_summary"]["error_records"], 1)
        self.assertEqual(report["batch_summary"]["vector_records"], 0)

    def test_missing_required_columns_and_id_are_reported(self):
        for empty in [False, True]:
            for kwargs in [{}, {"required_fields": ["status"]}, {"id_field": "custom_id"}]:
                with self.subTest(empty=empty, kwargs=kwargs):
                    path = self.vector(empty=empty)
                    result = VectorQualityChecker(path, **kwargs).check()[0]
                    checks = result["quality"]["checks"]
                    self.assertTrue(
                        any(c["rule_id"] == "RV04" and c["status"] == "ERROR" for c in checks)
                    )
                    self.assertEqual(result["quality"]["null_attributes_count"], 0)
                    self.assertEqual(result["quality"]["duplicate_id_count"], 0)
                    Path(path).unlink()

    def test_missing_crs_uses_r01_in_extractor_and_batch(self):
        path = self.vector(crs=False)
        raw = VectorMetadataExtractor(path).extract()[0]
        batch = BatchMetadataProcessor(str(self.root)).run()["datasets"][0]
        for rec in [raw, batch]:
            rules = {c["rule_id"] for c in rec["quality"]["checks"]}
            self.assertIn("R01", rules)
            self.assertNotIn("V01", rules)

    def test_crs_without_transform_is_missing_georeference(self):
        path = self.raster(transform=None)
        raw = RasterMetadataExtractor(path).extract()
        qa = RasterQualityChecker(path).check()
        self.assertTrue(raw["quality"]["missing_georeference"])
        self.assertEqual(set(raw["extent"].values()), {None})
        self.assertIsNone(raw["statistics"]["pixel_resolution"])
        self.assertFalse(qa["quality"]["missing_crs"])
        self.assertTrue(
            any(c["rule_id"] == "RR01" and c["status"] == "ERROR" for c in qa["quality"]["checks"])
        )

    def test_explicit_identity_transform_is_not_missing(self):
        path = self.raster(transform=(0, 1, 0, 0, 0, 1), crs=False)
        for result in [RasterMetadataExtractor(path).extract(), RasterQualityChecker(path).check()]:
            self.assertFalse(result["quality"]["missing_georeference"])

    def test_rotated_raster_uses_all_corners(self):
        path = self.raster(transform=(100, 2, 1, 200, 0.5, -3))
        rec = RasterMetadataExtractor(path).extract()
        self.assertEqual(rec["extent"], {"xmin": 100, "ymin": 191, "xmax": 107, "ymax": 201})
        self.assertEqual(
            rec["statistics"]["pixel_resolution"], [round(4.25**0.5, 4), round(10**0.5, 4)]
        )

    def test_right_angle_rotation_keeps_square_resolution(self):
        path = self.raster(transform=(100, 0, -2, 200, 2, 0))
        rec = RasterMetadataExtractor(path).extract()
        self.assertEqual(rec["statistics"]["pixel_resolution"], [2, 2])
        self.assertNotIn(
            "RR02", {c["rule_id"] for c in RasterQualityChecker(path).check()["quality"]["checks"]}
        )

    def test_nodata_thresholds_use_unrounded_counts(self):
        for count, expected in [
            (1, "INFO"),
            (35999, "INFO"),
            (36000, "WARNING"),
            (39999, "WARNING"),
            (40000, "ERROR"),
        ]:
            with self.subTest(count=count):
                values = np.arange(40000, dtype=np.float32).reshape(200, 200)
                values.flat[:count] = -9999
                result = RasterQualityChecker(self.raster(values)).check()
                checks = [c for c in result["quality"]["checks"] if c["rule_id"] == "RR03"]
                self.assertEqual([c["status"] for c in checks], [expected])


class TestEvaluationRegressions(unittest.TestCase):
    def test_missing_cases_are_not_true_negatives_or_crash_measurements(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            expected, actual, summary = [
                root / name for name in ["expected.csv", "actual.json", "summary.md"]
            ]
            with expected.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["case_id", "relative_path", "expected_status", "expected_rules"])
                writer.writerows(
                    [["clean", "clean.tif", "PASS", ""], ["bad", "bad.tif", "ERROR", "RR03"]]
                )
            for datasets, coverage, tn in [
                ([], "0/2 (0.00%)", 0),
                (
                    [{"identification": {"file_path": "clean.tif"}, "quality": {"checks": []}}],
                    "1/2 (50.00%)",
                    1,
                ),
            ]:
                with self.subTest(coverage=coverage):
                    actual.write_text(json.dumps({"datasets": datasets}), encoding="utf-8")
                    with (
                        patch.multiple(
                            evaluator,
                            EXPECTED_CSV=str(expected),
                            ACTUAL_JSON=str(actual),
                            SUMMARY_MD=str(summary),
                        ),
                        contextlib.redirect_stdout(io.StringIO()),
                    ):
                        evaluator.evaluate()
                    text = summary.read_text(encoding="utf-8")
                    self.assertIn(f"TN = {tn}, FN = 1", text)
                    self.assertIn(coverage, text)
                    self.assertIn("MISSING", text)
                    self.assertIn("chưa đo", text)
                    self.assertNotIn("21/21", text)


if __name__ == "__main__":
    unittest.main()
