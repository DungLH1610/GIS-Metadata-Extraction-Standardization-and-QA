"""Kiểm tra công cụ đo độc lập bằng dữ liệu tạm, không thay baseline."""

import contextlib
import csv
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from osgeo import gdal, osr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import crosscheck_raster as raster
from scripts import run_benchmark as bench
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


class TestBenchmarkMeasurement(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        self.inputs = self.root / "inputs"
        self.inputs.mkdir()
        self.vector = self.inputs / "a.geojson"
        self.vector.write_text(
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
        self.broken = self.inputs / "b.tif"
        self.broken.write_bytes(b"broken raster")
        (self.inputs / "a.prj").write_text("sidecar", encoding="utf-8")
        self.outputs = self.root / "outputs"
        self.outputs.mkdir()
        settings = patch.multiple(
            bench,
            TEMP_OUTPUT_DIR=str(self.outputs),
            MANIFEST_PATH=str(self.root / "manifest.json"),
            ENV_INFO_PATH=str(self.root / "missing-env.json"),
            RAW_JSON_OUT=str(self.root / "summary.json"),
            CSV_OUT=str(self.root / "summary.csv"),
            MD_OUT=str(self.root / "summary.md"),
        )
        settings.start()
        self.addCleanup(settings.stop)
        Path(bench.MANIFEST_PATH).write_text(
            json.dumps(
                [
                    {
                        "batch_name": "sample",
                        "directory": str(self.inputs),
                        "total_gis_datasets": 2,
                        "valid_datasets": 1,
                        "error_datasets": 1,
                        "total_size_mb": 0.1,
                    }
                ]
            ),
            encoding="utf-8",
        )

    def report(self, paths):
        records = [
            {
                "identification": {
                    "file_path": str(path),
                    "data_type": "raster" if path.suffix == ".tif" else "vector",
                },
                "quality": {
                    "checks": [{"rule_id": "B01", "status": "ERROR", "message": "Lỗi thử"}]
                    if path == self.broken
                    else []
                },
            }
            for path in paths
        ]
        errors = sum(path == self.broken for path in paths)
        summary = {
            "total_files_scanned": 2,
            "total_records": len(paths),
            "vector_records": len(paths) - errors,
            "raster_records": 0,
            "error_records": errors,
            "unsupported_files": [],
        }
        trial = {key: value for key, value in summary.items() if key != "unsupported_files"}
        trial.update(elapsed_sec=1.0, peak_ram_mb=25.0, unsupported_count=0)
        return {"batch_summary": summary, "datasets": records}, trial

    def coverage(self, report, trial):
        output = self.root / "report.json"
        output.write_text(json.dumps(report), encoding="utf-8")
        return bench._trial_coverage(bench._input_files(str(self.inputs)), str(output), trial)

    def test_coverage_counts_files_not_layers_or_errors(self):
        for paths, expected in [
            ([self.vector, self.vector, self.broken], 100.0),
            ([self.vector, self.vector], 50.0),
            ([], 0.0),
        ]:
            with self.subTest(paths=paths):
                report, trial = self.report(paths)
                self.assertEqual(self.coverage(report, trial), expected)
        with self.assertRaises(ValueError):
            bench._trial_coverage(set(), "unused.json", {})

    def test_bad_paths_and_inconsistent_counters_are_rejected(self):
        def change_summary(report, trial):
            report["batch_summary"]["total_records"] = 999

        def change_worker(report, trial):
            trial["total_files_scanned"] = 1

        def change_path(report, trial):
            report["datasets"][0]["identification"]["file_path"] = str(
                self.root / "foreign.geojson"
            )

        def empty_path(report, trial):
            report["datasets"][0]["identification"]["file_path"] = ""

        def bool_counter(report, trial):
            trial["error_records"] = True

        for mutate in [change_summary, change_worker, change_path, empty_path, bool_counter]:
            with self.subTest(mutate=mutate.__name__):
                report, trial = self.report([self.vector, self.broken])
                mutate(report, trial)
                with self.assertRaises(ValueError):
                    self.coverage(report, trial)

    def test_worker_produces_fresh_outputs_through_new_and_legacy_api(self):
        script = Path(__file__).resolve().parent / "run_benchmark.py"
        spec = importlib.util.spec_from_file_location("legacy_benchmark_measurement", script)
        legacy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(legacy)
        for module, tag in [(bench, "new"), (legacy, "old")]:
            with self.subTest(tag=tag), patch.object(module, "TEMP_OUTPUT_DIR", str(self.outputs)):
                trial = module.execute_single_trial(str(self.inputs), tag, 1)
                self.assertEqual(
                    set(trial),
                    {
                        "elapsed_sec",
                        "peak_ram_mb",
                        "total_files_scanned",
                        "total_records",
                        "vector_records",
                        "raster_records",
                        "error_records",
                        "unsupported_count",
                        "run_index",
                        "cache_condition",
                    },
                )
                self.assertEqual(trial["cache_condition"], "cold_or_first")
                self.assertEqual(trial["error_records"], 1)
                self.assertEqual(
                    bench._trial_coverage(
                        bench._input_files(str(self.inputs)),
                        str(self.outputs / f"{tag}_run1.json"),
                        trial,
                    ),
                    100.0,
                )
                self.assertTrue((self.outputs / f"{tag}_run1.html").is_file())
        self.assertFalse(list(self.outputs.glob("trial_*")))

    def test_failed_or_incomplete_worker_cannot_reuse_old_output(self):
        old = self.outputs / "sample_run1.json"
        old.write_text("old result", encoding="utf-8")
        _, trial = self.report([self.vector, self.broken])
        for code, stdout in [
            (9, ""),
            (0, "BENCHMARK_RESULT:" + json.dumps(trial)),
            (0, "no marker"),
        ]:
            with (
                self.subTest(code=code, stdout=stdout),
                patch.object(
                    bench.subprocess,
                    "run",
                    return_value=SimpleNamespace(
                        returncode=code, stdout=stdout, stderr="worker failure"
                    ),
                ),
            ):
                with self.assertRaises(RuntimeError):
                    bench.execute_single_trial(str(self.inputs), "sample", 1)
                self.assertEqual(old.read_text(encoding="utf-8"), "old result")
        self.assertFalse(list(self.outputs.glob("trial_*")))

    def test_summary_uses_lowest_trial_coverage_in_json_csv_and_markdown(self):
        def run_trial(input_dir, tag, index):
            paths = [self.vector] if index == 2 else [self.vector, self.broken]
            report, trial = self.report(paths)
            trial.update(run_index=index, cache_condition="cold_or_first" if index == 1 else "warm")
            (self.outputs / f"{tag}_run{index}.json").write_text(
                json.dumps(report), encoding="utf-8"
            )
            return trial

        with (
            patch.object(bench, "execute_single_trial", side_effect=run_trial),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            bench.run_all_benchmarks()
        payload = json.loads(Path(bench.RAW_JSON_OUT).read_text(encoding="utf-8"))
        self.assertEqual(
            set(payload), {"generated_at", "environment", "num_runs_per_scenario", "results"}
        )
        row = payload["results"][0]
        self.assertEqual(row["crash_isolation_pct"], 50.0)
        self.assertEqual(len(row["trials"]), 3)
        with Path(bench.CSV_OUT).open(encoding="utf-8", newline="") as stream:
            self.assertEqual(float(next(csv.DictReader(stream))["crash_isolation_pct"]), 50.0)
        markdown = Path(bench.MD_OUT).read_text(encoding="utf-8")
        self.assertIn("50.00%", markdown)
        self.assertNotIn("| 100% |", markdown)
        self.assertIn("không đo hay xóa cache", markdown)

    def test_manifest_mismatch_empty_input_and_changed_files_are_rejected(self):
        extra = self.inputs / "extra.tif"
        extra.touch()
        with patch.object(bench, "execute_single_trial") as worker, self.assertRaises(ValueError):
            bench.run_all_benchmarks()
        worker.assert_not_called()
        extra.unlink()

        def change_inputs(*args):
            extra.touch()
            return self.report([self.vector, self.broken])[1]

        with (
            patch.object(bench, "execute_single_trial", side_effect=change_inputs),
            self.assertRaises(ValueError),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            bench.run_all_benchmarks()
        extra.unlink()
        self.vector.unlink()
        self.broken.unlink()
        with self.assertRaises(ValueError):
            bench.run_all_benchmarks()
        self.assertFalse(Path(bench.RAW_JSON_OUT).exists())

    def test_worker_failure_does_not_publish_success_summary(self):
        with (
            patch.object(bench, "execute_single_trial", side_effect=RuntimeError("worker exit 9")),
            self.assertRaisesRegex(RuntimeError, "worker exit 9"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            bench.run_all_benchmarks()
        for filename in [bench.RAW_JSON_OUT, bench.CSV_OUT, bench.MD_OUT]:
            self.assertFalse(Path(filename).exists())


if __name__ == "__main__":
    unittest.main()
