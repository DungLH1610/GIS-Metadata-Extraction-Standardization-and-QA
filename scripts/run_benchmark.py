import argparse
import csv
import ctypes
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime

# Thêm thư mục gốc dự án vào sys.path khi chạy chế độ --worker
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.constants import RASTER_EXTENSIONS, VECTOR_EXTENSIONS

MANIFEST_PATH = "data/05_benchmark_results/benchmark_manifest.json"
ENV_INFO_PATH = "data/05_benchmark_results/environment_info.json"
RAW_JSON_OUT = "data/05_benchmark_results/benchmark_raw.json"
CSV_OUT = "data/05_benchmark_results/benchmark_results.csv"
MD_OUT = "data/05_benchmark_results/benchmark_results.md"
TEMP_OUTPUT_DIR = "benchmark_workspace/run_outputs"
NUM_RUNS = 3


def get_peak_ram_mb() -> float | None:
    """Đọc Peak Working Set RAM (MB) của tiến trình hiện tại trên Windows (bao gồm cả C++ GDAL)."""
    try:

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(counters)
        # HANDLE có độ rộng con trỏ; mặc định c_int của ctypes làm sai trên Windows 64-bit.
        get_process = ctypes.windll.kernel32.GetCurrentProcess
        get_process.argtypes = []
        get_process.restype = ctypes.c_void_p
        get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
        get_memory.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
            ctypes.c_ulong,
        ]
        get_memory.restype = ctypes.c_int
        h_proc = get_process()
        if get_memory(h_proc, ctypes.byref(counters), counters.cb):
            return round(counters.PeakWorkingSetSize / (1024 * 1024), 2)
    except Exception:
        pass
    return None


def run_worker(input_dir: str, out_json: str, out_html: str) -> None:
    """Chạy 1 lượt pipeline hoàn chỉnh (Batch -> JSON -> HTML) và in kết quả JSON ra stdout."""
    from src.batch_processor import BatchMetadataProcessor
    from src.reports.html import HtmlReportGenerator

    t0 = time.perf_counter()
    processor = BatchMetadataProcessor(input_dir)
    report = processor.save_to_json(out_json)
    HtmlReportGenerator.save_html(report, out_html)
    elapsed_sec = round(time.perf_counter() - t0, 4)

    summary = report.get("batch_summary", {})
    result = {
        "elapsed_sec": elapsed_sec,
        "peak_ram_mb": get_peak_ram_mb(),
        "total_files_scanned": summary.get("total_files_scanned", 0),
        "total_records": summary.get("total_records", 0),
        "vector_records": summary.get("vector_records", 0),
        "raster_records": summary.get("raster_records", 0),
        "error_records": summary.get("error_records", 0),
        "unsupported_count": len(summary.get("unsupported_files", [])),
    }
    print("BENCHMARK_RESULT:" + json.dumps(result, ensure_ascii=False))


def execute_single_trial(input_dir: str, tag: str, run_idx: int) -> dict:
    """Gọi tiến trình con sạch để đo 1 lượt chạy."""
    os.makedirs(TEMP_OUTPUT_DIR, exist_ok=True)
    out_json = os.path.join(TEMP_OUTPUT_DIR, f"{tag}_run{run_idx}.json")
    out_html = os.path.join(TEMP_OUTPUT_DIR, f"{tag}_run{run_idx}.html")

    # Đầu ra mới phải do chính lượt này tạo; không nhận nhầm JSON của lượt cũ.
    with tempfile.TemporaryDirectory(prefix="trial_", dir=TEMP_OUTPUT_DIR) as stage:
        fresh_json = os.path.join(stage, "report.json")
        fresh_html = os.path.join(stage, "report.html")
        cmd = [
            sys.executable,
            os.path.abspath(__file__),
            "--worker",
            "--input",
            input_dir,
            "--out-json",
            fresh_json,
            "--out-html",
            fresh_html,
        ]
        proc = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"Lượt đo {tag} (lần {run_idx}) bị lỗi (exit={proc.returncode}):\n{proc.stderr}"
            )

        for line in proc.stdout.splitlines():
            if line.startswith("BENCHMARK_RESULT:"):
                data = json.loads(line.split("BENCHMARK_RESULT:", 1)[1])
                if not os.path.isfile(fresh_json) or not os.path.isfile(fresh_html):
                    raise RuntimeError(f"Lượt đo {tag} thiếu đầu ra JSON/HTML mới.")
                os.replace(fresh_json, out_json)
                os.replace(fresh_html, out_html)
                data["run_index"] = run_idx
                # Giữ nhãn API cũ; chỉ biểu thị thứ tự, không xác nhận trạng thái cache.
                data["cache_condition"] = "cold_or_first" if run_idx == 1 else "warm"
                return data

    raise RuntimeError(f"Không đọc được kết quả BENCHMARK_RESULT từ {tag} (lần {run_idx}).")


def _file_key(path: str) -> str:
    return os.path.normcase(os.path.abspath(path))


def _input_files(input_dir: str) -> set[str]:
    """Liệt kê độc lập tệp GIS dự kiến, không lấy mẫu số từ kết quả worker."""
    if not os.path.isdir(input_dir):
        raise FileNotFoundError(f"Không tìm thấy thư mục benchmark: {input_dir}")
    return {
        _file_key(os.path.join(root, name))
        for root, _, names in os.walk(input_dir)
        for name in names
        if os.path.splitext(name)[1].lower() in VECTOR_EXTENSIONS | RASTER_EXTENSIONS
    }


def _trial_coverage(expected: set[str], output_path: str, trial: dict) -> float:
    """Đo độ phủ tệp có record; không suy ra recall QA hoặc xác suất chống crash."""
    if not expected:
        raise ValueError("Không đo độ phủ benchmark trên tập tệp GIS rỗng.")
    with open(output_path, encoding="utf-8") as stream:
        report = json.load(stream)
    summary = report["batch_summary"]
    records = report["datasets"]
    if not isinstance(records, list) or not isinstance(summary["unsupported_files"], list):
        raise ValueError("JSON benchmark không có danh sách record/unsupported_files hợp lệ.")
    actual = set()
    counts = {"vector_records": 0, "raster_records": 0, "error_records": 0}
    for record in records:
        ident = record["identification"]
        path = ident["file_path"]
        if not isinstance(path, str) or not path:
            raise ValueError("Record benchmark thiếu đường dẫn tệp.")
        actual.add(_file_key(path))
        if any(check["status"] == "ERROR" for check in record["quality"]["checks"]):
            counts["error_records"] += 1
        elif ident.get("data_type") in ("vector", "raster"):
            counts[ident["data_type"] + "_records"] += 1
        else:
            raise ValueError("Record benchmark có loại dữ liệu không hợp lệ.")
    if actual - expected:
        raise ValueError("JSON benchmark chứa record ngoài tập tệp GIS đầu vào.")
    observed = {
        **counts,
        "total_records": len(records),
        "total_files_scanned": len(expected),
        "unsupported_count": len(summary["unsupported_files"]),
    }
    for key, count in observed.items():
        recorded = summary.get(key) if key != "unsupported_count" else count
        if type(recorded) is not int or type(trial.get(key)) is not int:
            raise ValueError(f"Bộ đếm benchmark không phải số nguyên: {key}")
        if recorded != count or trial[key] != count:
            raise ValueError(f"Bộ đếm benchmark không khớp JSON/đầu vào: {key}")
    return 100.0 * len(actual) / len(expected)


def get_dir_size_mb(path: str) -> float:
    total_bytes = 0
    for root, _, files in os.walk(path):
        for fname in files:
            total_bytes += os.path.getsize(os.path.join(root, fname))
    return round(total_bytes / (1024 * 1024), 2)


def run_all_benchmarks() -> None:
    if not os.path.isfile(MANIFEST_PATH):
        raise FileNotFoundError(
            f"Không tìm thấy {MANIFEST_PATH}. Hãy chạy scripts/generate_benchmark_datasets.py trước."
        )

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    env_info = {}
    if os.path.isfile(ENV_INFO_PATH):
        with open(ENV_INFO_PATH, "r", encoding="utf-8") as f:
            env_info = json.load(f)

    # Thêm 1 kịch bản đo riêng trên thư mục DEM thực tế dung lượng lớn (nếu có)
    real_raster_dir = "data/02_realistic_openpit/OpenPit_Realistic_v1/raster"
    scenarios = list(manifest)
    if os.path.isdir(real_raster_dir):
        real_count = len(_input_files(real_raster_dir))
        scenarios.append(
            {
                "batch_name": "real_dem_single",
                "directory": real_raster_dir,
                "total_gis_datasets": real_count,
                "valid_datasets": real_count,
                "error_datasets": 0,
                "total_size_mb": get_dir_size_mb(real_raster_dir),
            }
        )

    all_results = []
    print("=== BẮT ĐẦU ĐO HIỆU NĂNG BENCHMARK (3 LẦN LẶP / MỨC TẢI) ===")

    for sc in scenarios:
        name = sc["batch_name"]
        in_dir = sc["directory"]
        expected = _input_files(in_dir)
        if not expected or len(expected) != sc["total_gis_datasets"]:
            raise ValueError(
                f"Kịch bản {name}: số tệp GIS thực tế không khớp manifest hoặc bằng 0."
            )
        print(
            f"\n>> Đang đo kịch bản [{name}] ({sc['total_gis_datasets']} dataset, {sc['total_size_mb']} MB)..."
        )

        trials = []
        coverages = []
        for r in range(1, NUM_RUNS + 1):
            trial = execute_single_trial(in_dir, name, r)
            if _input_files(in_dir) != expected:
                raise ValueError(f"Kịch bản {name}: tập tệp đầu vào thay đổi trong lúc đo.")
            output_path = os.path.join(TEMP_OUTPUT_DIR, f"{name}_run{r}.json")
            coverages.append(_trial_coverage(expected, output_path, trial))
            trials.append(trial)
            print(
                f"   - Lần {r} ({trial['cache_condition']:13}): "
                f"{trial['elapsed_sec']:7.3f}s | Peak RAM: {trial['peak_ram_mb']} MB | "
                f"Quét: {trial['total_files_scanned']} tệp | Bản ghi: {trial['total_records']} "
                f"(Lỗi B01/QA: {trial['error_records']}, Bỏ qua: {trial['unsupported_count']})"
            )

        times = [t["elapsed_sec"] for t in trials]
        rams = [t["peak_ram_mb"] for t in trials if t["peak_ram_mb"] is not None]
        med_time = round(statistics.median(times), 4)
        min_time = round(min(times), 4)
        max_time = round(max(times), 4)
        peak_ram = round(max(rams), 2) if rams else None
        scanned = trials[-1]["total_files_scanned"]
        throughput = round(scanned / med_time, 2) if med_time > 0 else 0.0

        summary_row = {
            "scenario": name,
            "input_dir": in_dir,
            "files_scanned": scanned,
            "total_size_mb": sc["total_size_mb"],
            "valid_expected": sc["valid_datasets"],
            "error_injected": sc["error_datasets"],
            "total_records": trials[-1]["total_records"],
            "error_records": trials[-1]["error_records"],
            "unsupported_count": trials[-1]["unsupported_count"],
            "run1_sec": times[0],
            "run2_sec": times[1],
            "run3_sec": times[2],
            "min_time_sec": min_time,
            "median_time_sec": med_time,
            "max_time_sec": max_time,
            "throughput_files_per_sec": throughput,
            "peak_ram_mb": peak_ram,
            # Giữ khóa cũ, đo giá trị bảo thủ nhất thay vì ghi cứng 100%.
            "crash_isolation_pct": min(coverages),
            "trials": trials,
        }
        all_results.append(summary_row)

    # 1. Xuất JSON thô đầy đủ
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "environment": env_info,
        "num_runs_per_scenario": NUM_RUNS,
        "results": all_results,
    }
    with open(RAW_JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    # 2. Xuất CSV phục vụ vẽ biểu đồ Excel/Python
    csv_fields = [
        "scenario",
        "files_scanned",
        "total_size_mb",
        "total_records",
        "error_records",
        "unsupported_count",
        "run1_sec",
        "run2_sec",
        "run3_sec",
        "min_time_sec",
        "median_time_sec",
        "max_time_sec",
        "throughput_files_per_sec",
        "peak_ram_mb",
        "crash_isolation_pct",
    ]
    with open(CSV_OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for row in all_results:
            writer.writerow({k: row[k] for k in csv_fields})

    # 3. Xuất bảng Markdown sẵn sàng đưa vào Luận văn
    md_lines = [
        "# Kết quả Đo Hiệu năng Pipeline (Benchmark — Tuần 10)\n",
        "## 1. Môi trường thực nghiệm",
        f"- **Thời gian đo:** {payload['generated_at']}",
        f"- **Hệ điều hành:** {env_info.get('os', 'N/A')}",
        f"- **CPU:** {env_info.get('processor', 'N/A')} ({env_info.get('cpu_logical_cores', 'N/A')} luồng)",
        f"- **RAM hệ thống:** {env_info.get('total_ram_gb', 'N/A')} GB",
        f"- **Python / GDAL:** Python {env_info.get('python_version', 'N/A')} | GDAL {env_info.get('gdal_version', 'N/A')}",
        f"- **Quy cách đo:** {NUM_RUNS} lần lặp/mức tải trong tiến trình độc lập; đo trọn luồng Batch → QA → JSON → HTML.",
        "- **Cache:** nhãn cold_or_first/warm giữ tương thích, chỉ biểu thị lượt đầu/lượt sau; không đo hay xóa cache hệ điều hành.",
        "- **crash_isolation_pct:** độ phủ tệp có record thấp nhất giữa các lượt hoàn tất, tính trên tập GIS liệt kê độc lập. Đây không phải recall QA hay xác suất chống crash. Worker lỗi làm phép đo dừng, không sinh tỷ lệ thành công.\n",
        "## 2. Bảng tổng hợp hiệu năng theo mức tải",
        "| Kịch bản | Số tệp GIS | Dung lượng (MB) | Tổng bản ghi | Bản ghi lỗi | Trung vị (s) | Khoảng [Min – Max] (s) | Thông lượng (tệp/s) | Peak RAM (MiB) | Độ phủ tệp tối thiểu |",
        "| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in all_results:
        ram_str = f"{r['peak_ram_mb']:.2f}" if r["peak_ram_mb"] is not None else "N/A"
        md_lines.append(
            f"| `{r['scenario']}` | {r['files_scanned']} | {r['total_size_mb']:.2f} | "
            f"{r['total_records']} | {r['error_records']} | **{r['median_time_sec']:.3f}** | "
            f"{r['min_time_sec']:.3f} – {r['max_time_sec']:.3f} | "
            f"{r['throughput_files_per_sec']:.2f} | {ram_str} | {r['crash_isolation_pct']:.2f}% |"
        )

    with open(MD_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print("\n=== HOÀN TẤT ĐO BENCHMARK ===")
    print(f"- JSON chi tiết : {RAW_JSON_OUT}")
    print(f"- Bảng CSV      : {CSV_OUT}")
    print(f"- Báo cáo MD    : {MD_OUT}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--input", default="")
    parser.add_argument("--out-json", default="")
    parser.add_argument("--out-html", default="")
    args = parser.parse_args()

    if args.worker:
        run_worker(args.input, args.out_json, args.out_html)
    else:
        run_all_benchmarks()
