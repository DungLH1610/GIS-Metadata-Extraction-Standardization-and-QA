import ctypes
import json
import os
import platform
import sys
from datetime import datetime

from osgeo import gdal


def get_total_ram_gb() -> float | None:
    """Lấy tổng dung lượng RAM vật lý (GB) trên Windows không cần thư viện ngoài."""
    try:

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        mem = MEMORYSTATUSEX()
        mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        return round(mem.ullTotalPhys / (1024**3), 2)
    except Exception:
        return None


def main() -> None:
    out_path = "data/05_benchmark_results/environment_info.json"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    env_info = {
        "captured_at": datetime.now().isoformat(timespec="seconds"),
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "cpu_logical_cores": os.cpu_count(),
        "total_ram_gb": get_total_ram_gb(),
        "python_version": sys.version.split()[0],
        "gdal_version": gdal.__version__,
        "conda_env": os.environ.get("CONDA_DEFAULT_ENV", "unknown"),
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(env_info, f, ensure_ascii=False, indent=2)

    print("=== THÔNG SỐ MÔI TRƯỜNG THỰC NGHIỆM (BASELINE) ===")
    for k, v in env_info.items():
        print(f"{k:20}: {v}")
    print(f"\nĐã lưu tại: {out_path}")


if __name__ == "__main__":
    main()
