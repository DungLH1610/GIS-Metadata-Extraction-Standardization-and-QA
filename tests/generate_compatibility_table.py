import json
import os

INPUT_JSON = "data/05_benchmark_results/public_t3_batch.json"
OUTPUT_MD = "data/05_benchmark_results/public_compatibility_report.md"


def classify_result(checks: list[dict]) -> tuple[str, str]:
    """Phân loại kết quả tương thích và tóm tắt vấn đề phát hiện (nếu có)."""
    if not checks:
        return "PASS", "Không phát hiện lỗi"

    statuses = {c.get("status") for c in checks}
    details = "; ".join(
        f"[{c.get('rule_id')}-{c.get('status')}] {c.get('message', '')}"
        for c in checks
    )

    if "ERROR" in statuses:
        return "FAIL (ERROR)", details
    if "WARNING" in statuses or "UNSUPPORTED" in statuses:
        return "PASS (WARNING)", details
    return "PASS (INFO)", details


def main() -> None:
    if not os.path.isfile(INPUT_JSON):
        raise FileNotFoundError(
            f"Không tìm thấy {INPUT_JSON}. Hãy chạy src/cli.py trên 03_public trước."
        )

    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        report = json.load(f)

    summary = report.get("batch_summary", {})
    datasets = report.get("datasets", [])

    lines = [
        "# Bảng Đánh giá Tương thích Dữ liệu Công khai Ngoài hệ thống (Tầng 3 — Tuần 10)\n",
        f"- **Thư mục nguồn:** `{summary.get('input_directory')}`",
        f"- **Tổng tệp GIS quét:** {summary.get('total_files_scanned', 0)}",
        f"- **Tổng bản ghi trích xuất:** {summary.get('total_records', 0)} "
        f"(Vector: {summary.get('vector_records', 0)}, Raster: {summary.get('raster_records', 0)}, "
        f"Lỗi cấp tệp/QA ERROR: {summary.get('error_records', 0)})",
        f"- **Tệp không hỗ trợ:** {len(summary.get('unsupported_files', []))}\n",
        "| Dataset / Layer | Format | CRS (EPSG) | Quy mô (Features / Pixels) | Result | Problem / Ghi nhận QA |",
        "| --- | :---: | :---: | --- | :---: | --- |",
    ]

    for rec in datasets:
        ident = rec.get("identification") or {}
        srs = rec.get("spatial_reference") or {}
        stats = rec.get("statistics") or {}
        schema = rec.get("schema") or {}
        checks = (rec.get("quality") or {}).get("checks") or []

        ds_name = ident.get("dataset_name") or "unknown"
        layer_name = ident.get("layer_name")
        label = f"`{ds_name}` / `{layer_name}`" if layer_name else f"`{ds_name}`"
        fmt = ident.get("file_format") or "Unknown"
        crs = srs.get("epsg_code") or srs.get("crs_name") or "Missing CRS"

        if ident.get("data_type") == "raster":
            w, h = stats.get("raster_width"), stats.get("raster_height")
            bands = stats.get("band_count")
            scale = f"{w}×{h} px, {bands} band"
        else:
            geom = schema.get("geometry_type")
            cnt = stats.get("feature_count")
            scale = f"{cnt} features ({geom})"

        result_label, problem = classify_result(checks)
        # Tránh làm vỡ bảng Markdown nếu thông báo có ký tự '|'
        problem = problem.replace("|", "/")
        lines.append(
            f"| {label} | {fmt} | `{crs}` | {scale} | **{result_label}** | {problem} |"
        )

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Đã xuất bảng Compatibility Matrix ra: {OUTPUT_MD}")


if __name__ == "__main__":
    main()