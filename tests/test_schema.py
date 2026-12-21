"""Xác minh hợp đồng JSON hiện hành bằng schema offline, không đổi pipeline."""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
if (ROOT / ".devtools").is_dir():
    sys.path.insert(0, str(ROOT / ".devtools"))

import numpy as np
from jsonschema import Draft202012Validator, ValidationError
from osgeo import gdal, osr
from referencing import Registry, Resource

from src.batch_processor import BatchMetadataProcessor
from src.extractors.raster import RasterMetadataExtractor
from src.extractors.vector import VectorMetadataExtractor
from src.normalizer import MetadataNormalizer


class TestSchema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metadata = json.loads(
            (ROOT / "schemas/metadata.schema.json").read_text(encoding="utf-8")
        )
        cls.batch = json.loads((ROOT / "schemas/batch.schema.json").read_text(encoding="utf-8"))
        registry = Registry().with_resources(
            (schema["$id"], Resource.from_contents(schema)) for schema in [cls.metadata, cls.batch]
        )
        cls.record_validator = Draft202012Validator(cls.metadata, registry=registry)
        cls.normalized_validator = Draft202012Validator(
            {"$ref": "urn:gis:metadata:1.0#/$defs/normalized"}, registry=registry
        )
        cls.batch_validator = Draft202012Validator(cls.batch, registry=registry)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def create_inputs(self):
        vector = self.root / "point.geojson"
        vector.write_text(
            json.dumps(
                {
                    "type": "FeatureCollection",
                    "features": [
                        {
                            "type": "Feature",
                            "properties": {"id": 1},
                            "geometry": {"type": "Point", "coordinates": [107, 21]},
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        raster = self.root / "grid.tif"
        ds = gdal.GetDriverByName("GTiff").Create(str(raster), 2, 2, 1, gdal.GDT_Float32)
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(32648)
        ds.SetProjection(srs.ExportToWkt())
        ds.SetGeoTransform((100, 2, 0, 200, 0, -2))
        band = ds.GetRasterBand(1)
        band.WriteArray(np.array([[1, 2], [3, 4]], dtype=np.float32))
        band = ds = None
        return str(vector), str(raster)

    def assert_record(self, record):
        # JSON Schema áp dụng cho JSON thật; NaN/Infinity không phải số JSON hợp lệ.
        value = json.loads(json.dumps(record, allow_nan=False))
        self.record_validator.validate(value)

    def test_schema_documents_and_examples_are_valid(self):
        for schema in [self.metadata, self.batch]:
            Draft202012Validator.check_schema(schema)
        raw = json.loads((ROOT / "metadata_schema_template.json").read_text(encoding="utf-8"))
        normalized = json.loads(
            (ROOT / "schemas/normalized.example.json").read_text(encoding="utf-8")
        )
        self.assert_record(raw)
        self.assert_record(normalized)
        self.assertEqual(normalized, MetadataNormalizer.normalize(raw))

    def test_raw_and_normalized_records_preserve_api_values(self):
        vector, raster = self.create_inputs()
        records = [
            (
                VectorMetadataExtractor(
                    vector, provenance_type="CUSTOM_SOURCE", source_url="local://sample"
                ).extract()[0],
                "vector",
            ),
            (RasterMetadataExtractor(raster).extract(), "raster"),
        ]
        for raw, kind in records:
            with self.subTest(kind=kind):
                self.assertNotIn("data_type", raw["identification"])
                self.assert_record(raw)
                normalized = MetadataNormalizer.normalize(raw, kind)
                self.assert_record(normalized)
                self.normalized_validator.validate(normalized)
                self.assertEqual(normalized["identification"]["data_type"], kind)
        self.assert_record(MetadataNormalizer.normalize(records[0][0], "custom_type"))

    def test_extractor_and_legacy_batch_errors_keep_different_shapes(self):
        for kind, extractor, suffix in [
            ("vector", VectorMetadataExtractor, "gpkg"),
            ("raster", RasterMetadataExtractor, "tif"),
        ]:
            with self.subTest(kind=kind):
                path = str(self.root / f"missing.{suffix}")
                raw = extractor(path).extract()
                raw = raw[0] if isinstance(raw, list) else raw
                self.assert_record(raw)
                self.assert_record(MetadataNormalizer.normalize(raw, kind))
                legacy = BatchMetadataProcessor(str(self.root))._build_batch_error_record(
                    path, kind, "Lỗi thử"
                )
                self.assertNotIn("data_type", legacy["statistics"])
                self.assert_record(legacy)
                with self.assertRaises(ValidationError):
                    self.normalized_validator.validate(legacy)

    def test_batch_output_and_counts_match_contract(self):
        self.create_inputs()
        (self.root / "corrupt.tif").write_text("Không phải TIFF", encoding="utf-8")
        (self.root / "notes.txt").write_text("Không phải GIS", encoding="utf-8")
        report = BatchMetadataProcessor(str(self.root)).run()
        self.batch_validator.validate(json.loads(json.dumps(report, allow_nan=False)))
        summary = report["batch_summary"]
        self.assertEqual(summary["total_files_scanned"], 3)
        self.assertEqual(summary["total_records"], len(report["datasets"]))
        self.assertEqual(
            (summary["vector_records"], summary["raster_records"], summary["error_records"]),
            (1, 1, 1),
        )
        self.assertEqual(len(summary["unsupported_files"]), 1)
        self.assertEqual(
            summary["total_records"],
            sum(summary[key] for key in ["vector_records", "raster_records", "error_records"]),
        )

    def test_invalid_record_shapes_are_rejected(self):
        vector, _ = self.create_inputs()
        valid = MetadataNormalizer.normalize(VectorMetadataExtractor(vector).extract()[0], "vector")
        mutations = [
            lambda r: r.update(schema_version="2.0"),
            lambda r: r.update(unexpected=True),
            lambda r: r["statistics"].pop("data_type"),
            lambda r: r["quality"].update(empty_geometry_count="0"),
            lambda r: r["quality"].update(
                checks=[{"rule_id": "B01", "status": "FATAL", "message": "Lỗi"}]
            ),
            lambda r: r["extent"].update(xmin="100"),
            lambda r: r["statistics"].update(pixel_resolution=[1]),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                invalid = copy.deepcopy(valid)
                mutate(invalid)
                with self.assertRaises(ValidationError):
                    self.record_validator.validate(invalid)

    def test_batch_does_not_accept_raw_records(self):
        vector, _ = self.create_inputs()
        report = BatchMetadataProcessor(str(self.root)).run()
        report["datasets"][0] = VectorMetadataExtractor(vector).extract()[0]
        with self.assertRaises(ValidationError):
            self.batch_validator.validate(report)


if __name__ == "__main__":
    unittest.main()
