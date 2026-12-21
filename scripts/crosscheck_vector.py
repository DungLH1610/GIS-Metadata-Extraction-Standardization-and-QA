import csv
import json
import os
import re
import subprocess

RAW_LOGS_DIR = "data/06_crosscheck_results/raw_logs"
CSV_OUT = "data/06_crosscheck_results/vector_crosscheck.csv"
MD_OUT = "data/06_crosscheck_results/vector_crosscheck_report.md"
TOLERANCE = 1e-4

TOOL_JSON_FILES = [
    "data/06_crosscheck_results/tool_realistic.json",
    "data/06_crosscheck_results/tool_public_t3.json",
]

VECTOR_SAMPLES = [
    ("V1", "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/openpit_realistic_layers.gpkg"),
    ("V2", "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/stockpiles.shp"),
    ("V3", "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/blast_holes.geojson"),
    ("V4", "data/ha_tu_gis_pilot_v1/data/03_public/vector/ha_tu_osm_roads_water.gpkg"),
    ("V5", "data/ha_tu_gis_pilot_v1/data/03_public/vector/ha_tu_planning_history.gpkg"),
    ("V6", "data/ha_tu_gis_pilot_v1/data/03_public/vector/ha_tu_environment_points.gpkg"),
]

FIELD_LINE_RE = re.compile(
    r"^([^:\s][^:]*?):\s+(Integer64|Integer|Real|String|DateTime|Date|Time|Binary|StringList|IntegerList|RealList)\b"
)


def normalize_geom(geom_str: str | None) -> tuple[str, bool]:
    """Chuẩn hóa tên hình học và cờ has_z để so sánh nhất quán giữa OGR text và công cụ."""
    if not geom_str:
        return "unknown", False
    s = geom_str.strip()
    has_z = ("3D" in s) or s.upper().endswith("Z") or (" Z" in s.upper())
    cleaned = re.sub(r"\b3D\b", "", s, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", "", cleaned).rstrip("Zz").lower()
    return cleaned, has_z


def parse_ogrinfo_output(raw_text: str) -> dict[str, dict]:
    """Phân tích đầu ra văn bản của lệnh 'ogrinfo -al -so' cho từng layer."""
    layers = {}
    blocks = re.split(r"(?=^Layer name:\s*)", raw_text, flags=re.MULTILINE)

    for block in blocks:
        if not block.startswith("Layer name:"):
            continue

        m_name = re.search(r"^Layer name:\s*(.+)$", block, flags=re.MULTILINE)
        if not m_name:
            continue
        layer_name = m_name.group(1).strip()

        m_geom = re.search(r"^Geometry:\s*(.+)$", block, flags=re.MULTILINE)
        geom_raw = m_geom.group(1).strip() if m_geom else None

        m_count = re.search(r"^Feature Count:\s*(\d+)", block, flags=re.MULTILINE)
        feature_count = int(m_count.group(1)) if m_count else None

        m_ext = re.search(
            r"^Extent:\s*\(([-\d.eE+]+),\s*([-\d.eE+]+)\)\s*-\s*\(([-\d.eE+]+),\s*([-\d.eE+]+)\)",
            block,
            flags=re.MULTILINE,
        )
        extent = (
            {
                "xmin": float(m_ext.group(1)),
                "ymin": float(m_ext.group(2)),
                "xmax": float(m_ext.group(3)),
                "ymax": float(m_ext.group(4)),
            }
            if m_ext
            else None
        )

        # Lấy mã EPSG cuối cùng trong khối Layer SRS WKT (là mã của chính hệ tọa độ CRS)
        srs_match = re.search(
            r"^Layer SRS WKT:\s*\n(.*?)(?=^(?:FID Column|Geometry Column|[A-Za-z0-9_]+:\s)|\Z)",
            block,
            flags=re.MULTILINE | re.DOTALL,
        )
        epsg_code = None
        if srs_match:
            epsg_matches = re.findall(r'ID\["EPSG",\s*(\d+)\]', srs_match.group(1))
            if epsg_matches:
                epsg_code = f"EPSG:{epsg_matches[-1]}"

        # Đọc danh sách tên trường thuộc tính
        fields = []
        in_wkt = False
        for line in block.splitlines():
            if line.startswith("Layer SRS WKT:"):
                in_wkt = True
                continue
            if in_wkt:
                if line.startswith(
                    (
                        " ",
                        "\t",
                        "PROJCRS",
                        "GEOGCRS",
                        "GEOGCS",
                        "PROJCS",
                        "COMPOUNDCRS",
                        "BOUNDCRS",
                        "(unknown)",
                    )
                ):
                    continue
                in_wkt = False
            if line.startswith(
                (
                    "Layer name:",
                    "Geometry:",
                    "Feature Count:",
                    "Extent:",
                    "Metadata:",
                    "FID Column",
                    "Geometry Column",
                )
            ):
                continue
            m_field = FIELD_LINE_RE.match(line)
            if m_field:
                fields.append(m_field.group(1).strip())

        layers[layer_name] = {
            "geometry_raw": geom_raw,
            "feature_count": feature_count,
            "extent": extent,
            "epsg_code": epsg_code,
            "fields": fields,
        }
    return layers


def load_tool_records() -> dict[tuple[str, str], dict]:
    """Nạp toàn bộ bản ghi Vector từ các tệp JSON đầu ra của công cụ."""
    index = {}
    for jpath in TOOL_JSON_FILES:
        if not os.path.isfile(jpath):
            raise FileNotFoundError(f"Thiếu tệp JSON nguồn: {jpath}. Hãy chạy Bước 1 trước.")
        with open(jpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        for rec in data.get("datasets", []):
            ident = rec.get("identification") or {}
            if ident.get("data_type") != "vector":
                continue
            fpath = os.path.normpath(ident.get("file_path", "")).replace("\\", "/")
            lname = ident.get("layer_name") or ""
            index[(fpath, lname)] = rec
    return index


def compare_extent(tool_ext: dict | None, ref_ext: dict | None) -> bool:
    if tool_ext is None and ref_ext is None:
        return True
    if not tool_ext or not ref_ext:
        return False
    return all(
        tool_ext.get(k) is not None and abs(float(tool_ext[k]) - float(ref_ext[k])) <= TOLERANCE
        for k in ("xmin", "ymin", "xmax", "ymax")
    )


def main() -> None:
    os.makedirs(RAW_LOGS_DIR, exist_ok=True)
    tool_index = load_tool_records()

    rows = []
    total_checks = 0
    passed_checks = 0

    print("=== ĐỐI CHIẾU CHÉO NHÓM VECTOR (TOOL JSON vs. ogrinfo) ===")

    for code, rel_path in VECTOR_SAMPLES:
        if not os.path.isfile(rel_path):
            raise FileNotFoundError(f"Không tìm thấy tệp mẫu {code}: {rel_path}")

        proc = subprocess.run(
            ["ogrinfo", "-al", "-so", rel_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode != 0:
            raise RuntimeError(f"ogrinfo lỗi trên {rel_path}:\n{proc.stderr}")

        log_path = os.path.join(RAW_LOGS_DIR, f"{code}_ogrinfo.txt")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(proc.stdout)

        ref_layers = parse_ogrinfo_output(proc.stdout)
        norm_rel = os.path.normpath(rel_path).replace("\\", "/")

        for lname, ref in ref_layers.items():
            # Tìm bản ghi khớp đuôi đường dẫn và tên lớp trong JSON công cụ
            matched_rec = None
            for (tfpath, tlname), rec in tool_index.items():
                if tfpath.endswith(norm_rel) and tlname == lname:
                    matched_rec = rec
                    break

            if matched_rec is None:
                rows.append(
                    {
                        "sample_id": code,
                        "file": os.path.basename(rel_path),
                        "layer": lname,
                        "crs_match": "MISS",
                        "geom_match": "MISS",
                        "count_match": "MISS",
                        "extent_match": "MISS",
                        "fields_match": "MISS",
                        "overall": "LỆCH (Không thấy bản ghi)",
                        "note": "Thiếu bản ghi trong JSON công cụ",
                    }
                )
                total_checks += 5
                continue

            t_crs = (matched_rec.get("spatial_reference") or {}).get("epsg_code")
            t_geom_raw = (matched_rec.get("schema") or {}).get("geometry_type")
            t_has_z = bool((matched_rec.get("schema") or {}).get("has_z"))
            t_count = (matched_rec.get("statistics") or {}).get("feature_count")
            t_ext = matched_rec.get("extent")
            t_fields = [
                f.get("name") for f in (matched_rec.get("schema") or {}).get("fields") or []
            ]

            ref_geom_norm, ref_has_z = normalize_geom(ref["geometry_raw"])
            t_geom_norm, _ = normalize_geom(t_geom_raw)

            c_crs = t_crs == ref["epsg_code"]
            c_geom = (t_geom_norm == ref_geom_norm) and (t_has_z == ref_has_z)
            c_count = t_count == ref["feature_count"]
            c_ext = compare_extent(t_ext, ref["extent"])
            c_fields = set(t_fields) == set(ref["fields"])

            checks = [c_crs, c_geom, c_count, c_ext, c_fields]
            total_checks += len(checks)
            passed_checks += sum(checks)

            notes = []
            if not c_crs:
                notes.append(f"CRS: tool={t_crs} vs ref={ref['epsg_code']}")
            if not c_geom:
                notes.append(
                    f"Geom/Z: tool=({t_geom_raw},Z={t_has_z}) vs ref=({ref['geometry_raw']},Z={ref_has_z})"
                )
            if not c_count:
                notes.append(f"Count: tool={t_count} vs ref={ref['feature_count']}")
            if not c_ext:
                notes.append("Extent vượt ngưỡng +-1e-4")
            if not c_fields:
                notes.append(f"Fields lệch: tool={t_fields} vs ref={ref['fields']}")

            overall = "KHỚP" if all(checks) else "LỆCH"
            print(
                f"[{overall:4}] {code} | {lname:20} | "
                f"CRS:{'OK' if c_crs else 'NO'} Geom/Z:{'OK' if c_geom else 'NO'} "
                f"Count:{'OK' if c_count else 'NO'} Ext:{'OK' if c_ext else 'NO'} "
                f"Fields:{'OK' if c_fields else 'NO'}"
                + (f" -> {'; '.join(notes)}" if notes else "")
            )

            rows.append(
                {
                    "sample_id": code,
                    "file": os.path.basename(rel_path),
                    "layer": lname,
                    "crs_match": "KHỚP" if c_crs else "LỆCH",
                    "geom_match": "KHỚP" if c_geom else "LỆCH",
                    "count_match": "KHỚP" if c_count else "LỆCH",
                    "extent_match": "KHỚP" if c_ext else "LỆCH",
                    "fields_match": "KHỚP" if c_fields else "LỆCH",
                    "overall": overall,
                    "note": "; ".join(notes) if notes else f"CRS={t_crs}, n={t_count}, Z={t_has_z}",
                }
            )

    accuracy = (passed_checks / total_checks * 100.0) if total_checks else 0.0
    matched_layers = sum(1 for r in rows if r["overall"] == "KHỚP")

    with open(CSV_OUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    md_lines = [
        "# Kết quả Đối chiếu Chéo Nhóm Vector (Tool JSON vs. `ogrinfo` — Tuần 11)\n",
        f"- **Tổng số tệp mẫu / lớp đối chiếu:** {len(VECTOR_SAMPLES)} tệp / {len(rows)} lớp Vector",
        f"- **Số lớp khớp hoàn toàn (5/5 tiêu chí):** **{matched_layers}/{len(rows)}**",
        f"- **Tỷ lệ khớp cấp trường tiêu chí:** **{passed_checks}/{total_checks} ({accuracy:.2f}%)**",
        "- **Ngưỡng dung sai tọa độ Extent:** $\\pm 10^{-4}$",
        "- **Log gốc độc lập:** `data/06_crosscheck_results/raw_logs/V1_ogrinfo.txt` … `V6_ogrinfo.txt`\n",
        "| Mã | Tệp dữ liệu | Lớp (Layer) | CRS | Geom & Z | Feature Count | Extent | Fields | Kết luận | Ghi chú |",
        "| :---: | --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | --- |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['sample_id']} | `{r['file']}` | `{r['layer']}` | {r['crs_match']} | "
            f"{r['geom_match']} | {r['count_match']} | {r['extent_match']} | {r['fields_match']} | "
            f"**{r['overall']}** | {r['note']} |"
        )

    with open(MD_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(
        f"\nTổng kết Vector: {matched_layers}/{len(rows)} lớp khớp hoàn toàn | Tiêu chí: {passed_checks}/{total_checks} ({accuracy:.2f}%)"
    )
    print(f"- CSV : {CSV_OUT}")
    print(f"- MD  : {MD_OUT}")


if __name__ == "__main__":
    main()
