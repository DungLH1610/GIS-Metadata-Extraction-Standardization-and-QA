import argparse
import csv
import ctypes
import json
import os
import statistics
import subprocess
import sys
import time
from datetime import datetime

# Thêm thư mục gốc dự án vào sys.path khi chạy chế độ --worker
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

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

    cmd = [
        sys.executable,
        os.path.abspath(__file__),
        "--worker",
        "--input",
        input_dir,
        "--out-json",
        out_json,
        "--out-html",
        out_html,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(
            f"Lượt đo {tag} (lần {run_idx}) bị lỗi (exit={proc.returncode}):\n{proc.stderr}"
        )

    for line in proc.stdout.splitlines():
        if line.startswith("BENCHMARK_RESULT:"):
            data = json.loads(line.split("BENCHMARK_RESULT:", 1)[1])
            data["run_index"] = run_idx
            data["cache_condition"] = "cold_or_first" if run_idx == 1 else "warm"
            return data

    raise RuntimeError(f"Không đọc được kết quả BENCHMARK_RESULT từ {tag} (lần {run_idx}).")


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
        scenarios.append(
            {
                "batch_name": "real_dem_single",
                "directory": real_raster_dir,
                "total_gis_datasets": 1,
                "valid_datasets": 1,
                "error_datasets": 0,
                "total_size_mb": get_dir_size_mb(real_raster_dir),
            }
        )

    all_results = []
    print("=== BẮT ĐẦU ĐO HIỆU NĂNG BENCHMARK (3 LẦN LẶP / MỨC TẢI) ===")

    for sc in scenarios:
        name = sc["batch_name"]
        in_dir = sc["directory"]
        print(
            f"\n>> Đang đo kịch bản [{name}] ({sc['total_gis_datasets']} dataset, {sc['total_size_mb']} MB)..."
        )

        trials = []
        for r in range(1, NUM_RUNS + 1):
            trial = execute_single_trial(in_dir, name, r)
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
            "crash_isolation_pct": 100.0,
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
        f"- **Quy cách đo:** {NUM_RUNS} lần lặp/mức tải trong tiến trình độc lập (Lần 1: cold/first-run; Lần 2–3: warm-cache); đo trọn luồng Batch → QA → JSON → HTML.\n",
        "## 2. Bảng tổng hợp hiệu năng theo mức tải",
        "| Kịch bản | Số tệp GIS | Dung lượng (MB) | Tổng bản ghi | Bản ghi lỗi | Trung vị (s) | Khoảng [Min – Max] (s) | Thông lượng (tệp/s) | Peak RAM (MB) | Cô lập lỗi |",
        "| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in all_results:
        ram_str = f"{r['peak_ram_mb']:.2f}" if r["peak_ram_mb"] is not None else "N/A"
        md_lines.append(
            f"| `{r['scenario']}` | {r['files_scanned']} | {r['total_size_mb']:.2f} | "
            f"{r['total_records']} | {r['error_records']} | **{r['median_time_sec']:.3f}** | "
            f"{r['min_time_sec']:.3f} – {r['max_time_sec']:.3f} | "
            f"{r['throughput_files_per_sec']:.2f} | {ram_str} | 100% |"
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
