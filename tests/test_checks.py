"""Kiểm tra cổng xác minh không che lỗi môi trường hoặc test bị bỏ qua."""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import check


class TestChecks(unittest.TestCase):
    def test_missing_runtime_stops_before_tests(self):
        output = io.StringIO()
        with (
            patch.object(check, "check_tools", return_value=True),
            patch.object(check, "read_runtime", side_effect=ImportError("Thiếu osgeo")),
            patch.object(check, "run_tests") as tests,
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(check.main(["--stage", "tests"]), 1)
            tests.assert_not_called()
        self.assertIn("LỖI MÔI TRƯỜNG", output.getvalue())

    def test_strict_runtime_rejects_version_mismatch(self):
        with (
            patch.object(check, "read_runtime", return_value={"python": "0.0.0"}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertTrue(check.check_runtime())
            self.assertFalse(check.check_runtime(strict=True))

    def test_empty_skipped_or_failed_suite_is_not_success(self):
        previous = Path.cwd()
        for count, passed, skipped, expected in [
            (0, True, [], 1),
            (1, True, [("case", "fixture thiếu")], 1),
            (1, False, [], 1),
            (1, True, [], 0),
        ]:
            with self.subTest(count=count, passed=passed, skipped=skipped):
                suite = Mock()
                suite.countTestCases.return_value = count
                result = SimpleNamespace(wasSuccessful=lambda: passed, skipped=skipped)
                with (
                    patch.object(check.unittest.defaultTestLoader, "discover", return_value=suite),
                    patch.object(check.unittest, "TextTestRunner") as runner,
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    runner.return_value.run.return_value = result
                    self.assertEqual(check.run_tests(), expected)
                self.assertEqual(Path.cwd(), previous)


if __name__ == "__main__":
    unittest.main()
