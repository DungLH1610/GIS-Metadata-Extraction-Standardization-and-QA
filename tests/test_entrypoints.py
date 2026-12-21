"""Kiểm tra tương thích import và lệnh chạy sau khi tổ chức lại package."""

import contextlib
import importlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from src.cli import build_parser


class TestEntrypoints(unittest.TestCase):
    CLI_ENTRYPOINTS = (("src/cli.py",), ("-m", "src"))

    def run_python(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", *map(str, args)],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )

    def test_legacy_imports_export_the_same_classes(self):
        aliases = (
            ("src.vector_extractor", "src.extractors.vector", "VectorMetadataExtractor"),
            ("src.raster_extractor", "src.extractors.raster", "RasterMetadataExtractor"),
            ("src.vector_quality_checker", "src.quality.vector", "VectorQualityChecker"),
            ("src.raster_quality_checker", "src.quality.raster", "RasterQualityChecker"),
            ("src.html_report_generator", "src.reports.html", "HtmlReportGenerator"),
        )
        for old_module, new_module, class_name in aliases:
            with self.subTest(module=old_module):
                self.assertIs(
                    getattr(importlib.import_module(old_module), class_name),
                    getattr(importlib.import_module(new_module), class_name),
                )

    def test_cli_entrypoints_produce_equivalent_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_dir = Path(tmp) / "input"
            input_dir.mkdir()
            # Một vector nhỏ giúp kiểm tra CLI thực sự đi qua extractor/QA.
            (input_dir / "point.geojson").write_text(
                json.dumps(
                    {
                        "type": "FeatureCollection",
                        "features": [
                            {
                                "type": "Feature",
                                "properties": {"id": 1},
                                "geometry": {"type": "Point", "coordinates": [107.1, 21.0]},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            reports = []
            for idx, entrypoint in enumerate(self.CLI_ENTRYPOINTS):
                with self.subTest(entrypoint=entrypoint):
                    out_json = Path(tmp) / f"report_{idx}.json"
                    out_html = Path(tmp) / f"report_{idx}.html"
                    result = self.run_python(
                        *entrypoint,
                        "--input",
                        input_dir,
                        "--output",
                        out_json,
                        "--html",
                        out_html,
                        "--provenance",
                        "SYNTHETIC",
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    report = json.loads(out_json.read_text(encoding="utf-8"))
                    self.assertEqual(report["batch_summary"]["total_records"], 1)
                    self.assertEqual(report["batch_summary"]["error_records"], 0)
                    self.assertIn("<!DOCTYPE html>", out_html.read_text(encoding="utf-8"))
                    report["batch_summary"].pop("generated_at")
                    reports.append(report)
            self.assertEqual(reports[0], reports[1])

    def test_cli_entrypoints_preserve_error_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            for entrypoint in self.CLI_ENTRYPOINTS:
                with self.subTest(entrypoint=entrypoint):
                    output = Path(tmp) / "result.json"
                    result = self.run_python(
                        *entrypoint,
                        "--input",
                        Path(tmp) / "missing",
                        "--output",
                        output,
                    )
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertFalse(output.exists())

    def test_relocated_benchmark_worker_runs_from_repo_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_dir = Path(tmp) / "input"
            input_dir.mkdir()
            out_json = Path(tmp) / "batch.json"
            out_html = Path(tmp) / "report.html"
            for script in ("scripts/run_benchmark.py", "tests/run_benchmark.py"):
                with self.subTest(script=script):
                    result = self.run_python(
                        script,
                        "--worker",
                        "--input",
                        input_dir,
                        "--out-json",
                        out_json,
                        "--out-html",
                        out_html,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    payload = next(
                        line.removeprefix("BENCHMARK_RESULT:")
                        for line in result.stdout.splitlines()
                        if line.startswith("BENCHMARK_RESULT:")
                    )
                    result_data = json.loads(payload)
                    self.assertEqual(result_data["total_files_scanned"], 0)
                    if sys.platform == "win32":
                        self.assertIsInstance(result_data["peak_ram_mb"], (int, float))
                        self.assertGreater(result_data["peak_ram_mb"], 0)
                    self.assertTrue(out_json.is_file())
                    self.assertTrue(out_html.is_file())

    def test_cli_preserves_options_and_defaults(self):
        parser = build_parser()
        for flags in (("-i", "input", "-o", "output"), ("--input", "input", "--output", "output")):
            args = parser.parse_args(flags)
            self.assertEqual(
                vars(args),
                {
                    "input": "input",
                    "output": "output",
                    "html": None,
                    "provenance": None,
                },
            )
        for provenance in ("SYNTHETIC", "PUBLIC_ORIGINAL", "PUBLIC_DERIVED"):
            args = parser.parse_args(
                [
                    "-i",
                    "input",
                    "-o",
                    "output",
                    "--html",
                    "report.html",
                    "--provenance",
                    provenance,
                ]
            )
            self.assertEqual(args.html, "report.html")
            self.assertEqual(args.provenance, provenance)

    def test_cli_preserves_argument_error_exit_code(self):
        for entrypoint in self.CLI_ENTRYPOINTS:
            for args in ((), ("-i", "input", "-o", "output", "--provenance", "INVALID")):
                with self.subTest(entrypoint=entrypoint, args=args):
                    result = self.run_python(*entrypoint, *args)
                    self.assertEqual(result.returncode, 2)

    def test_legacy_evaluator_preserves_configurable_paths(self):
        spec = importlib.util.spec_from_file_location(
            "legacy_evaluator",
            ROOT_DIR / "tests/evaluate_error_cases.py",
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            expected = Path(tmp) / "expected.csv"
            actual = Path(tmp) / "actual.json"
            summary = Path(tmp) / "summary.md"
            expected.write_text(
                "case_id,relative_path,expected_status,expected_rules\n"
                "CUSTOM,sample.geojson,PASS,\n",
                encoding="utf-8",
            )
            actual.write_text(
                json.dumps(
                    {
                        "datasets": [
                            {
                                "identification": {"file_path": "sample.geojson"},
                                "quality": {"checks": []},
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            module.EXPECTED_CSV = str(expected)
            module.ACTUAL_JSON = str(actual)
            module.SUMMARY_MD = str(summary)
            with contextlib.redirect_stdout(io.StringIO()):
                module.evaluate()
            self.assertIn("CUSTOM", summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
