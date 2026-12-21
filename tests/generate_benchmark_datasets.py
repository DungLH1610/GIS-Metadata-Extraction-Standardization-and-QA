"""Đường dẫn tương thích; implementation ở scripts/generate_benchmark_datasets.py."""

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
from scripts._compat import run_legacy_script as _run_legacy_script

_run_legacy_script("generate_benchmark_datasets.py", globals())
