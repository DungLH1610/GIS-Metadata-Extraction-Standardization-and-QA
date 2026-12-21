import json
import os
import shutil

WORKSPACE_DIR = "benchmark_workspace"
MANIFEST_OUT = "data/05_benchmark_results/benchmark_manifest.json"

# Nguồn mẫu sạch (phủ đủ 4 định dạng: .gpkg, .shp, .geojson, .tif)
VALID_SOURCES = [
    ("gpkg", "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/openpit_realistic_layers.gpkg"),
    ("shp", "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/stockpiles.shp"),
    ("geojson", "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/blast_holes.geojson"),
    ("tif", "data/03_error_cases/raster_errors/r_clean_dem.tif"),
]

# Nguồn mẫu lỗi (kiểm thử đồng thời Crash Isolation B01 và bắt lỗi QA)
ERROR_SOURCES = [
    ("corrupt_tif", "data/03_error_cases/system_errors/s_corrupt_raster.tif"),
    ("corrupt_geojson", "data/03_error_cases/system_errors/s_corrupt_geojson.geojson"),
    ("invalid_gpkg", "data/03_error_cases/vector_errors/v_invalid_polygon.gpkg"),
    ("no_crs_gpkg", "data/03_error_cases/vector_errors/v_missing_crs.gpkg"),
    ("all_nodata_tif", "data/03_error_cases/raster_errors/r_all_nodata_100.tif"),
]

SHP_SIDECARS = (".shx", ".dbf", ".prj", ".cpg")

# Cấu hình 3 mức tải theo BENCHMARK_PLAN.md: (tên, tổng tệp GIS, số tệp lỗi)
BATCH_CONFIGS = [
    ("batch_10", 10, 1),
    ("batch_100", 100, 5),
    ("batch_500", 500, 25),
]


def verify_sources_exist() -> None:
    missing = [p for _, p in VALID_SOURCES + ERROR_SOURCES if not os.path.isfile(p)]
    if missing:
        raise FileNotFoundError(
            "Thiếu tệp nguồn để nhân bản Benchmark:\n- " + "\n- ".join(missing)
        )


def copy_dataset(src_path: str, dest_dir: str, new_stem: str) -> None:
    """Sao chép 1 dataset GIS (tự động chép kèm tệp phụ nếu là Shapefile)."""
    ext = os.path.splitext(src_path)[1].lower()
    shutil.copy2(src_path, os.path.join(dest_dir, new_stem + ext))

    if ext == ".shp":
        src_base = os.path.splitext(src_path)[0]
        for sidecar_ext in SHP_SIDECARS:
            sidecar_src = src_base + sidecar_ext
            if os.path.isfile(sidecar_src):
                shutil.copy2(sidecar_src, os.path.join(dest_dir, new_stem + sidecar_ext))


def get_dir_size_mb(directory: str) -> float:
    total_bytes = 0
    for root, _, files in os.walk(directory):
        for fname in files:
            total_bytes += os.path.getsize(os.path.join(root, fname))
    return round(total_bytes / (1024 * 1024), 2)


def generate_batch(name: str, total_files: int, error_files: int) -> dict:
    batch_dir = os.path.join(WORKSPACE_DIR, name)
    if os.path.exists(batch_dir):
        shutil.rmtree(batch_dir)

    valid_dir = os.path.join(batch_dir, "valid")
    error_dir = os.path.join(batch_dir, "errors")
    os.makedirs(valid_dir, exist_ok=True)
    os.makedirs(error_dir, exist_ok=True)

    valid_count = total_files - error_files
    format_counts = {"gpkg": 0, "shp": 0, "geojson": 0, "tif": 0}

    # 1. Nhân bản luân phiên 4 định dạng sạch
    for i in range(valid_count):
        fmt, src_path = VALID_SOURCES[i % len(VALID_SOURCES)]
        copy_dataset(src_path, valid_dir, f"valid_{fmt}_{i + 1:04d}")
        format_counts[fmt] += 1

    # 2. Nhân bản luân phiên các ca lỗi
    for i in range(error_files):
        tag, src_path = ERROR_SOURCES[i % len(ERROR_SOURCES)]
        copy_dataset(src_path, error_dir, f"err_{tag}_{i + 1:04d}")

    size_mb = get_dir_size_mb(batch_dir)
    return {
        "batch_name": name,
        "directory": batch_dir.replace("\\", "/"),
        "total_gis_datasets": total_files,
        "valid_datasets": valid_count,
        "error_datasets": error_files,
        "valid_format_breakdown": format_counts,
        "total_size_mb": size_mb,
    }


def main() -> None:
    verify_sources_exist()
    os.makedirs(WORKSPACE_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(MANIFEST_OUT), exist_ok=True)

    manifest = []
    print("=== SINH DỮ LIỆU BENCHMARK 3 MỨC TẢI (10 - 100 - 500 TỆP) ===")
    for name, total_n, err_n in BATCH_CONFIGS:
        info = generate_batch(name, total_n, err_n)
        manifest.append(info)
        print(
            f"[{name:9}] Tổng: {info['total_gis_datasets']:3} dataset "
            f"(Sạch: {info['valid_datasets']:3}, Lỗi: {info['error_datasets']:2}) | "
            f"Dung lượng: {info['total_size_mb']:6.2f} MB | "
            f"Định dạng sạch: {info['valid_format_breakdown']}"
        )

    with open(MANIFEST_OUT, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"\nĐã lưu bảng cấu trúc tải tại: {MANIFEST_OUT}")


if __name__ == "__main__":
    main()