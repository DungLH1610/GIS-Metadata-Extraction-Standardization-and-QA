"""Kiểm tra import an toàn và lệnh generator cũ/mới trong thư mục tạm."""

import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from osgeo import ogr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.batch_processor import BatchMetadataProcessor


class TestGenerators(unittest.TestCase):
    def run_python(self, cwd, *args):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", *map(str, args)],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_imports_do_not_write_files_or_directories(self):
        paths = [
            ROOT / folder / name
            for folder in ["scripts", "tests"]
            for name in [
                "create_qa_vector_samples.py",
                "create_qa_raster_samples.py",
                "create_error_cases_vector.py",
                "create_error_cases_raster_and_system.py",
            ]
        ]
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_python(
                tmp,
                "-c",
                "import runpy, sys; [runpy.run_path(p, run_name='import_probe') for p in sys.argv[1:]]",
                *paths,
            )
            self.assertEqual(result.stdout, "")
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_generators_keep_both_cli_paths_and_fixture_quality(self):
        for kind, expected_count in [("vector", 6), ("raster", 7)]:
            results = []
            for folder in ["scripts", "tests"]:
                with self.subTest(kind=kind, folder=folder), tempfile.TemporaryDirectory() as tmp:
                    self.run_python(tmp, ROOT / folder / f"create_qa_{kind}_samples.py")
                    report = BatchMetadataProcessor(
                        str(Path(tmp) / "tests" / f"qa_{kind}_data")
                    ).run()
                    self.assertEqual(report["batch_summary"]["total_records"], expected_count)
                    findings = {
                        r["identification"]["dataset_name"]: r["quality"]
                        for r in report["datasets"]
                    }
                    results.append(findings)
                    if kind == "vector":
                        self.assertEqual(findings["empty_geometry"]["empty_geometry_count"], 1)
                        self.assertEqual(findings["duplicate_id"]["duplicate_id_count"], 1)
                    else:
                        self.assertEqual(findings["clean_dem"]["checks"], [])
                        self.assertIn(
                            "RR03", [c["rule_id"] for c in findings["raster_all_nodata"]["checks"]]
                        )
            self.assertEqual(results[0], results[1])

    def test_legacy_helpers_keep_configurable_output_and_sample_globals(self):
        with tempfile.TemporaryDirectory() as tmp:
            for kind in ["vector", "raster"]:
                with self.subTest(kind=kind):
                    spec = importlib.util.spec_from_file_location(
                        f"legacy_{kind}",
                        ROOT / "tests" / f"create_qa_{kind}_samples.py",
                    )
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    module.OUT_DIR = str(Path(tmp) / kind)
                    if kind == "vector":
                        self.assertEqual(module.mixed_geojson["type"], "FeatureCollection")
                        module.create_gpkg(
                            "one.gpkg", "points", ogr.wkbPoint, None, [], [("POINT (1 2)", {})]
                        )
                        self.assertTrue((Path(module.OUT_DIR) / "one.gpkg").is_file())
                    else:
                        self.assertEqual(module.gradient_data.shape, (20, 20))
                        module.create_geotiff(
                            "one.tif", module.gradient_data, module.normal_gt, module.utm_wkt
                        )
                        self.assertTrue((Path(module.OUT_DIR) / "one.tif").is_file())
                    with contextlib.redirect_stdout(io.StringIO()):
                        module.main()
                    self.assertGreater(len(list(Path(module.OUT_DIR).iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
