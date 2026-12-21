import csv
import json
import math
import os
import re
import subprocess
import sys

# Thêm thư mục gốc vào sys.path để import RasterMetadataExtractor cho R1
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.extractors.raster import RasterMetadataExtractor

RAW_LOGS_DIR = "data/06_crosscheck_results/raw_logs"
CSV_OUT = "data/06_crosscheck_results/raster_crosscheck.csv"
MD_OUT = "data/06_crosscheck_results/raster_crosscheck_report.md"
TOLERANCE = 1e-4

TOOL_JSON_FILES = [
    "data/06_crosscheck_results/tool_realistic.json",
    "data/06_crosscheck_results/tool_public_t3.json",
]

RASTER_SAMPLES = [
    ("R1", "tests/test_data/dem_khu_mo.tif"),
    ("R2", "data/02_realistic_openpit/OpenPit_Realistic_v1/raster/mo_ha_tu.tiff"),
    ("R3", "data/ha_tu_gis_pilot_v1/data/03_public/raster/ha_tu_copernicus_glo30.tif"),
    ("R4", "data/ha_tu_gis_pilot_v1/data/03_public/raster/ha_tu_worldcover_2021.tif"),
]


def load_tool_raster_index() -> dict[str, dict]:
    """Nạp các bản ghi Raster từ JSON đầu ra của công cụ."""
    index = {}
    for jpath in TOOL_JSON_FILES:
        if not os.path.isfile(jpath):
            continue
        with open(jpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        for rec in data.get("datasets", []):
            ident = rec.get("identification") or {}
            if ident.get("data_type") != "raster":
                continue
            fpath = os.path.normpath(ident.get("file_path", "")).replace("\\", "/")
            index[fpath] = rec
    return index


def extract_epsg_from_gdalinfo(info: dict) -> str | None:
    """Lấy mã EPSG cuối cùng trong WKT từ đầu ra gdalinfo -json."""
    wkt = (info.get("coordinateSystem") or {}).get("wkt") or ""
    matches = re.findall(r'ID\["EPSG",\s*(\d+)\]', wkt)
    if matches:
        return f"EPSG:{matches[-1]}"
    return None


def approx_equal(a, b, tol: float = TOLERANCE) -> bool:
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= tol


def compare_nodata(tool_nd, ref_nd) -> bool:
    """So sánh giá trị NoData (xử lý an toàn None và NaN)."""

    def is_nan_val(v) -> bool:
        if isinstance(v, float) and math.isnan(v):
            return True
        if isinstance(v, str) and v.strip().lower() == "nan":
            return True
        return False

    if tool_nd is None and ref_nd is None:
        return True
    if is_nan_val(tool_nd) and is_nan_val(ref_nd):
        return True
    if tool_nd is None or ref_nd is None or is_nan_val(tool_nd) or is_nan_val(ref_nd):
        return False
    return abs(float(tool_nd) - float(ref_nd)) <= TOLERANCE


def compare_resolution(tool_res, ref_res_pair: tuple[float, float]) -> bool:
    """Hỗ trợ cả 2 quy ước lưu pixel_resolution: cặp [rx, ry] hoặc 1 số float."""
    if isinstance(tool_res, (list, tuple)) and len(tool_res) >= 2:
        return approx_equal(tool_res[0], ref_res_pair[0]) and approx_equal(
            tool_res[1], ref_res_pair[1]
        )
    if isinstance(tool_res, (int, float)):
        return approx_equal(tool_res, ref_res_pair[0]) and approx_equal(tool_res, ref_res_pair[1])
    return False


def _reference_spatial(info: dict) -> tuple[tuple[float, float] | None, dict | None]:
    """Tính tham chiếu từ gdalinfo, độc lập với helper của pipeline cần đối chiếu."""
    transform = info.get("geoTransform")
    if transform is None:
        return None, None
    if len(transform) != 6 or not all(math.isfinite(float(value)) for value in transform):
        raise ValueError("GeoTransform tham chiếu phải có sáu hệ số hữu hạn.")
    x0, dx, rx, y0, ry, dy = map(float, transform)
    resolution = (math.hypot(dx, ry), math.hypot(rx, dy))
    width, height = info["size"]
    corners = [
        (x0 + c * dx + r * rx, y0 + c * ry + r * dy)
        for c, r in ((0, 0), (width, 0), (0, height), (width, height))
    ]
    xs, ys = zip(*corners)
    return resolution, {"xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys)}


def extract_exact_minmax(band: dict) -> tuple[float | None, float | None]:
    """Ưu tiên STATISTICS_MINIMUM/MAXIMUM đủ chữ số thập phân thay vì minimum/maximum làm tròn 3 chữ số."""
    meta_default = (band.get("metadata") or {}).get("") or {}
    raw_min = meta_default.get("STATISTICS_MINIMUM", band.get("minimum"))
    raw_max = meta_default.get("STATISTICS_MAXIMUM", band.get("maximum"))
    try:
        min_v = float(raw_min) if raw_min is not None else None
    except (TypeError, ValueError):
        min_v = None
    try:
        max_v = float(raw_max) if raw_max is not None else None
    except (TypeError, ValueError):
        max_v = None
    return min_v, max_v


def main() -> None:
    os.makedirs(RAW_LOGS_DIR, exist_ok=True)
    tool_index = load_tool_raster_index()

    # Tắt ghi tệp phụ .aux.xml khi chạy gdalinfo -stats để giữ nguyên dữ liệu gốc
    env = os.environ.copy()
    env["GDAL_PAM_ENABLED"] = "NO"

    rows = []
    total_checks = 0
    passed_checks = 0

    print("=== ĐỐI CHIẾU CHÉO NHÓM RASTER (TOOL JSON vs. gdalinfo -json -stats) ===")

    for code, rel_path in RASTER_SAMPLES:
        if not os.path.isfile(rel_path):
            raise FileNotFoundError(f"Không tìm thấy tệp mẫu {code}: {rel_path}")

        proc = subprocess.run(
            ["gdalinfo", "-json", "-stats", rel_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"gdalinfo lỗi trên {rel_path}:\n{proc.stderr}")

        log_path = os.path.join(RAW_LOGS_DIR, f"{code}_gdalinfo.json")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(proc.stdout)

        ref = json.loads(proc.stdout)
        norm_rel = os.path.normpath(rel_path).replace("\\", "/")

        # Tìm bản ghi trong JSON công cụ; nếu chưa có (như R1) thì trích trực tiếp
        matched_rec = None
        for tfpath, rec in tool_index.items():
            if tfpath.endswith(norm_rel):
                matched_rec = rec
                break
        if matched_rec is None:
            matched_rec = RasterMetadataExtractor(rel_path).extract()

        # Thông số từ công cụ
        t_crs = (matched_rec.get("spatial_reference") or {}).get("epsg_code")
        t_stats = matched_rec.get("statistics") or {}
        t_ext = matched_rec.get("extent") or {}
        t_w, t_h = t_stats.get("raster_width"), t_stats.get("raster_height")
        t_bands = t_stats.get("band_count")
        t_dtype = t_stats.get("data_type")
        t_nodata = t_stats.get("nodata_value")
        t_res = t_stats.get("pixel_resolution")
        t_min, t_max = t_stats.get("min_value"), t_stats.get("max_value")

        # Thông số chuẩn từ gdalinfo -json -stats
        ref_crs = extract_epsg_from_gdalinfo(ref)
        ref_size = ref.get("size") or [None, None]
        ref_w, ref_h = ref_size[0], ref_size[1]
        bands = ref.get("bands") or []
        ref_bands = len(bands)
        b1 = bands[0] if bands else {}
        ref_dtype = b1.get("type")
        ref_nodata = b1.get("noDataValue")
        ref_min, ref_max = extract_exact_minmax(b1)

        ref_res_pair, ref_ext = _reference_spatial(ref)

        # So khớp 7 nhóm tiêu chí
        c_crs = t_crs == ref_crs
        c_dim = (t_w == ref_w) and (t_h == ref_h) and (t_bands == ref_bands)
        c_dtype = str(t_dtype).lower() == str(ref_dtype).lower()
        c_nodata = compare_nodata(t_nodata, ref_nodata)
        c_res = t_res is None if ref_res_pair is None else compare_resolution(t_res, ref_res_pair)
        c_ext = all(
            approx_equal(t_ext.get(k), ref_ext[k] if ref_ext is not None else None)
            for k in ("xmin", "ymin", "xmax", "ymax")
        )
        c_minmax = approx_equal(t_min, ref_min) and approx_equal(t_max, ref_max)

        checks = [c_crs, c_dim, c_dtype, c_nodata, c_res, c_ext, c_minmax]
        total_checks += len(checks)
        passed_checks += sum(checks)

        notes = []
        if not c_crs:
            notes.append(f"CRS: tool={t_crs} vs ref={ref_crs}")
        if not c_dim:
            notes.append(
                f"Dim/Band: tool=({t_w}x{t_h},{t_bands}) vs ref=({ref_w}x{ref_h},{ref_bands})"
            )
        if not c_dtype:
            notes.append(f"DataType: tool={t_dtype} vs ref={ref_dtype}")
        if not c_nodata:
            notes.append(f"NoData: tool={t_nodata} vs ref={ref_nodata}")
        if not c_res:
            notes.append(f"Res: tool={t_res} vs ref={ref_res_pair}")
        if not c_ext:
            notes.append("Extent vượt ngưỡng +-1e-4")
        if not c_minmax:
            notes.append(f"Min/Max: tool=({t_min},{t_max}) vs ref=({ref_min},{ref_max})")

        overall = "KHỚP" if all(checks) else "LỆCH"
        print(
            f"[{overall:4}] {code} | {os.path.basename(rel_path):30} | "
            f"CRS:{'OK' if c_crs else 'NO'} Dim:{'OK' if c_dim else 'NO'} "
            f"Type:{'OK' if c_dtype else 'NO'} ND:{'OK' if c_nodata else 'NO'} "
            f"Res:{'OK' if c_res else 'NO'} Ext:{'OK' if c_ext else 'NO'} "
            f"MinMax:{'OK' if c_minmax else 'NO'}" + (f" -> {'; '.join(notes)}" if notes else "")
        )

        rows.append(
            {
                "sample_id": code,
                "file": os.path.basename(rel_path),
                "crs_match": "KHỚP" if c_crs else "LỆCH",
                "dim_band_match": "KHỚP" if c_dim else "LỆCH",
                "dtype_match": "KHỚP" if c_dtype else "LỆCH",
                "nodata_match": "KHỚP" if c_nodata else "LỆCH",
                "res_match": "KHỚP" if c_res else "LỆCH",
                "extent_match": "KHỚP" if c_ext else "LỆCH",
                "minmax_match": "KHỚP" if c_minmax else "LỆCH",
                "overall": overall,
                "note": "; ".join(notes)
                if notes
                else f"{t_crs}, {t_w}x{t_h}, {t_dtype}, [{t_min}, {t_max}]",
            }
        )

    accuracy = (passed_checks / total_checks * 100.0) if total_checks else 0.0
    matched_files = sum(1 for r in rows if r["overall"] == "KHỚP")

    with open(CSV_OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    md_lines = [
        "# Kết quả Đối chiếu Chéo Nhóm Raster (Tool JSON vs. `gdalinfo -json -stats` — Tuần 11)\n",
        f"- **Tổng số tệp Raster đối chiếu:** {len(rows)} tệp ({', '.join(r['sample_id'] for r in rows)})",
        f"- **Số tệp khớp hoàn toàn (7/7 tiêu chí):** **{matched_files}/{len(rows)}**",
        f"- **Tỷ lệ khớp cấp trường tiêu chí:** **{passed_checks}/{total_checks} ({accuracy:.2f}%)**",
        "- **Ngưỡng dung sai số thực (Extent, Pixel Size, Min/Max):** $\\pm 10^{-4}$",
        f"- **Log gốc độc lập:** `{RAW_LOGS_DIR}`; mỗi mẫu có tệp `<mã>_gdalinfo.json`.",
        "- Thiếu affine ở cả hai phía được coi là khớp metadata thiếu, không phải georeference hợp lệ.\n",
        "| Mã | Tệp Raster | CRS | Kích thước & Band | Data Type | NoData | Pixel Size | Extent | Min / Max | Kết luận | Ghi chú |",
        "| :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['sample_id']} | `{r['file']}` | {r['crs_match']} | {r['dim_band_match']} | "
            f"{r['dtype_match']} | {r['nodata_match']} | {r['res_match']} | {r['extent_match']} | "
            f"{r['minmax_match']} | **{r['overall']}** | {r['note']} |"
        )

    with open(MD_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(
        f"\nTổng kết Raster: {matched_files}/{len(rows)} tệp khớp hoàn toàn | Tiêu chí: {passed_checks}/{total_checks} ({accuracy:.2f}%)"
    )
    print(f"- CSV : {CSV_OUT}")
    print(f"- MD  : {MD_OUT}")


if __name__ == "__main__":
    main()
