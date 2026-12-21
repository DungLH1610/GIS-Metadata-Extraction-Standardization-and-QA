"""Giữ hợp đồng record và cô lập lỗi khi tách pipeline."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import constants
from src.batch_processor import BatchMetadataProcessor
from src.extractors.raster import RasterMetadataExtractor
from src.extractors.vector import VectorMetadataExtractor
from src.normalizer import MetadataNormalizer
from src.quality.raster import RasterQualityChecker
from src.quality.vector import VectorQualityChecker


class TestPipelineContract(unittest.TestCase):
    def test_extension_sets_remain_mutable_and_independent(self):
        for classes, attribute, expected, defaults in [
            (
                [VectorMetadataExtractor, VectorQualityChecker],
                "VECTOR_EXTENSIONS",
                {".gpkg", ".shp", ".geojson"},
                constants.VECTOR_EXTENSIONS,
            ),
            (
                [RasterMetadataExtractor, RasterQualityChecker],
                "RASTER_EXTENSIONS",
                {".tif", ".tiff"},
                constants.RASTER_EXTENSIONS,
            ),
        ]:
            sets = [cls.SUPPORTED_EXTENSIONS for cls in classes]
            sets.append(getattr(BatchMetadataProcessor, attribute))
            self.assertEqual(defaults, expected)
            for extensions in sets:
                self.assertIs(type(extensions), set)
                self.assertEqual(extensions, expected)
            self.assertEqual(len({id(value) for value in sets}), 3)
            try:
                sets[0].add(".custom")
                for other in [*sets[1:], defaults]:
                    self.assertNotIn(".custom", other)
            finally:
                sets[0].discard(".custom")

    def test_schema_version_class_overrides_still_reach_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            for cls, suffix in [
                (VectorMetadataExtractor, ".gpkg"),
                (RasterMetadataExtractor, ".tif"),
            ]:
                with patch.object(cls, "SCHEMA_VERSION", "custom"):
                    record = cls(str(Path(tmp) / ("missing" + suffix))).extract()
                    if isinstance(record, list):
                        record = record[0]
                    self.assertEqual(record["schema_version"], "custom")
            with patch.object(BatchMetadataProcessor, "SCHEMA_VERSION", "custom"):
                processor = BatchMetadataProcessor(tmp)
                record = processor._build_batch_error_record("missing.gpkg", "vector", "Lỗi thử")
                self.assertEqual(record["schema_version"], "custom")
                self.assertEqual(processor.run()["schema_version"], "custom")
        self.assertEqual(constants.SCHEMA_VERSION, "1.0")

    def test_error_records_keep_legacy_shapes_and_independent_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "missing.gpkg")
            vector = VectorMetadataExtractor(path).extract()[0]
            raster = RasterMetadataExtractor(str(Path(tmp) / "missing.tif")).extract()
            batch = BatchMetadataProcessor(tmp)._build_batch_error_record(path, "vector", "Lỗi thử")
        keys = {
            "schema_version",
            "identification",
            "spatial_reference",
            "extent",
            "schema",
            "statistics",
            "quality",
        }
        for record in [vector, raster, batch]:
            self.assertEqual(set(record), keys)
            self.assertEqual(record["schema_version"], "1.0")
            self.assertEqual(record["quality"]["checks"][0]["status"], "ERROR")
        self.assertEqual(vector["identification"]["provenance_type"], "SYNTHETIC")
        self.assertEqual(raster["identification"]["provenance_type"], "PUBLIC_ORIGINAL")
        self.assertEqual(batch["identification"]["provenance_type"], "UNKNOWN")
        self.assertNotIn("data_type", vector["identification"])
        self.assertEqual(batch["identification"]["data_type"], "vector")
        self.assertIn("data_type", vector["statistics"])
        self.assertNotIn("data_type", batch["statistics"])
        vector["schema"]["fields"].append({"name": "changed"})
        vector["quality"]["checks"].clear()
        self.assertEqual(raster["schema"]["fields"], [])
        self.assertEqual(len(raster["quality"]["checks"]), 1)

    def test_batch_keeps_prior_layers_and_continues_after_normalization_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ["a.gpkg", "b.gpkg"]:
                (Path(tmp) / name).touch()
            processor = BatchMetadataProcessor(tmp)
            records = [
                {"identification": {"layer_name": name}, "quality": {"checks": []}}
                for name in ["good", "bad", "later"]
            ]
            normalize = MetadataNormalizer.normalize

            def normalize_record(record, data_type):
                if record["identification"]["layer_name"] == "bad":
                    raise ValueError("Lỗi chuẩn hóa layer")
                return normalize(record, data_type)

            with (
                patch.object(processor, "_extract_records", side_effect=[records[:2], records[2:]]),
                patch.object(MetadataNormalizer, "normalize", side_effect=normalize_record),
            ):
                report = processor.run()
        summary = report["batch_summary"]
        self.assertEqual((summary["total_files_scanned"], summary["total_records"]), (2, 3))
        self.assertEqual((summary["vector_records"], summary["error_records"]), (2, 1))
        self.assertEqual(
            [r["identification"]["layer_name"] for r in report["datasets"]], ["good", None, "later"]
        )
        self.assertIn(
            "Lỗi chuẩn hóa layer", report["datasets"][1]["quality"]["checks"][0]["message"]
        )


if __name__ == "__main__":
    unittest.main()
