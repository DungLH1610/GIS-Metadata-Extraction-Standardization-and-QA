"""Một lệnh kiểm tra môi trường, lint/format và test; không sửa dữ liệu đầu vào."""

import argparse
import importlib.metadata
import json
import os
import platform
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEVTOOLS = ROOT / ".devtools"


def activate_tools() -> None:
    """Ưu tiên công cụ local đã ghim, chỉ trong tiến trình kiểm tra này."""
    if DEVTOOLS.is_dir() and str(DEVTOOLS) not in sys.path:
        sys.path.insert(0, str(DEVTOOLS))
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))


def check_tools() -> bool:
    """Báo rõ công cụ thiếu/sai phiên bản trước khi chạy lint hoặc test."""
    errors = []
    for line in (ROOT / "requirements-dev.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        name, expected = line.strip().split("==")
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = "chưa cài"
        if actual != expected:
            errors.append(f"{name}: {actual}; cần {expected}")
    if errors:
        print("[LỖI CÔNG CỤ] " + "; ".join(errors))
        print(
            "Cài bằng cùng Python GIS: python -m pip install --target .devtools -r requirements-dev.txt"
        )
    return not errors


def read_runtime() -> dict:
    """Kiểm tra cả driver và cầu nối NumPy/GDAL bằng raster nhỏ trong RAM."""
    import numpy as np
    from osgeo import gdal, ogr

    gdal.UseExceptions()
    for name in ("GPKG", "ESRI Shapefile", "GeoJSON"):
        if ogr.GetDriverByName(name) is None:
            raise RuntimeError(f"Thiếu driver vector {name}")
    if gdal.GetDriverByName("GTiff") is None:
        raise RuntimeError("Thiếu driver GeoTIFF")
    ds = gdal.GetDriverByName("MEM").Create("", 2, 2, 1, gdal.GDT_Float32)
    band = ds.GetRasterBand(1)
    values = np.array([[1, 2], [3, 4]], dtype=np.float32)
    band.WriteArray(values)
    if not np.array_equal(band.ReadAsArray(), values):
        raise RuntimeError("Cầu nối GDAL/NumPy đọc lại sai dữ liệu")
    band = ds = None
    return {"python": platform.python_version(), "gdal": gdal.__version__, "numpy": np.__version__}


def check_runtime(strict: bool = False) -> bool:
    """Phân biệt lỗi runtime với khác phiên bản baseline đã kiểm chứng."""
    try:
        actual = read_runtime()
    except (ImportError, RuntimeError, OSError) as exc:
        print(f"[LỖI MÔI TRƯỜNG] {exc}")
        print("Dùng Python GIS có osgeo + NumPy; xem docs/DEVELOPMENT.md.")
        return False
    expected = json.loads((ROOT / "runtime.json").read_text(encoding="utf-8"))
    differences = [
        f"{key}: {value} (mốc {expected[key]})"
        for key, value in actual.items()
        if value != expected[key]
    ]
    print("Runtime: " + json.dumps(actual, ensure_ascii=False), flush=True)
    if differences:
        print("[KHÁC BASELINE] " + "; ".join(differences))
    return not (strict and differences)


def run_lint() -> int:
    """Chạy chế độ chỉ kiểm tra; kế thừa runtime nhưng không cài/sửa gì."""
    env = os.environ.copy()
    if DEVTOOLS.is_dir():
        env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(DEVTOOLS), env.get("PYTHONPATH")]))
    for args in [("check",), ("format", "--check")]:
        command = [sys.executable, "-B", "-m", "ruff", *args, "src", "scripts", "tests"]
        result = subprocess.run(command, cwd=ROOT, env=env, check=False)
        if result.returncode:
            return result.returncode
    return 0


def run_tests() -> int:
    """Không báo đạt nếu suite rỗng hoặc thiếu fixture làm test bị skip."""
    previous_dir = Path.cwd()
    try:
        os.chdir(ROOT)
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        if suite.countTestCases() == 0:
            print("[LỖI TEST] Không tìm thấy test.")
            return 1
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        if result.skipped:
            print(
                f"[LỖI TEST] {len(result.skipped)} test bị skip; cần kiểm tra fixture/môi trường."
            )
        return 0 if result.wasSuccessful() and not result.skipped else 1
    finally:
        os.chdir(previous_dir)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("all", "environment", "lint", "tests"), default="all")
    parser.add_argument(
        "--strict-runtime", action="store_true", help="Yêu cầu khớp phiên bản runtime.json"
    )
    args = parser.parse_args(argv)
    activate_tools()
    if not check_tools():
        return 1
    if args.stage != "lint" and not check_runtime(args.strict_runtime):
        return 1
    if args.stage in ("all", "lint"):
        status = run_lint()
        if status:
            return status
    if args.stage in ("all", "tests"):
        return run_tests()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
