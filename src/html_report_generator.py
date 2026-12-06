import html
import json
import os
from typing import Union


class HtmlReportGenerator:
    """Sinh báo cáo HTML tĩnh trực quan từ kết quả JSON tổng hợp của BatchMetadataProcessor."""

    @staticmethod
    def _escape(value) -> str:
        if value is None:
            return "—"
        return html.escape(str(value))

    @staticmethod
    def _determine_status(record: dict) -> tuple[str, str]:
        """Xác định trạng thái tổng quan và lớp CSS màu cho từng bản ghi."""
        checks = record.get("quality", {}).get("checks", [])
        statuses = {c.get("status") for c in checks}
        if "ERROR" in statuses:
            return "ERROR", "badge-error"
        if "WARNING" in statuses or "UNSUPPORTED" in statuses:
            return "WARNING", "badge-warning"
        if "INFO" in statuses:
            return "PASS (INFO)", "badge-info"
        return "PASS", "badge-pass"

    @classmethod
    def _render_checks(cls, checks: list[dict]) -> str:
        if not checks:
            return '<span class="muted">Không phát hiện lỗi</span>'
        items = []
        for c in checks:
            rule_id = cls._escape(c.get("rule_id", "RULE"))
            status = cls._escape(c.get("status", "INFO"))
            msg = cls._escape(c.get("message", ""))
            items.append(f"<li><strong>[{rule_id} - {status}]</strong> {msg}</li>")
        return f'<ul class="check-list">{"".join(items)}</ul>'

    @classmethod
    def _render_stats_summary(cls, record: dict) -> str:
        ident = record.get("identification", {})
        stats = record.get("statistics", {})
        schema = record.get("schema", {})
        if ident.get("data_type") == "raster":
            w, h = stats.get("raster_width"), stats.get("raster_height")
            bands = stats.get("band_count")
            res = stats.get("pixel_resolution")
            mn, mx = stats.get("min_value"), stats.get("max_value")
            return (
                f"Kích thước: {cls._escape(w)} × {cls._escape(h)} | "
                f"Bands: {cls._escape(bands)}<br>"
                f"Độ phân giải: {cls._escape(res)} | Min/Max: {cls._escape(mn)} / {cls._escape(mx)}"
            )
        geom = schema.get("geometry_type")
        count = stats.get("feature_count")
        fields_n = len(schema.get("fields", []))
        return (
            f"Hình học: {cls._escape(geom)} | "
            f"Đối tượng: {cls._escape(count)} | Trường: {fields_n}"
        )

    @classmethod
    def generate_html(cls, report_data: dict) -> str:
        """Tạo chuỗi HTML hoàn chỉnh từ dict báo cáo batch (chống lỗi thiếu khóa)."""
        if not isinstance(report_data, dict):
            raise ValueError("Dữ liệu báo cáo đầu vào phải là kiểu dict hợp lệ.")

        summary = report_data.get("batch_summary")
        if not isinstance(summary, dict):
            summary = {}

        datasets = report_data.get("datasets")
        if not isinstance(datasets, list):
            datasets = []

        unsupported = summary.get("unsupported_files")
        if not isinstance(unsupported, list):
            unsupported = []

        rows_html = []
        for idx, rec in enumerate(datasets, start=1):
            if not isinstance(rec, dict):
                continue
            ident = rec.get("identification") or {}
            srs = rec.get("spatial_reference") or {}
            quality = rec.get("quality") or {}
            checks = quality.get("checks") if isinstance(quality.get("checks"), list) else []
            status_label, badge_cls = cls._determine_status(rec)

            layer_str = ident.get("layer_name") or "(Raster)"
            crs_str = srs.get("epsg_code") or srs.get("crs_name") or "Thiếu CRS"

            rows_html.append(
                f"""
                <tr>
                    <td>{idx}</td>
                    <td>
                        <strong>{cls._escape(ident.get('dataset_name'))}</strong><br>
                        <span class="muted">Layer: {cls._escape(layer_str)}</span><br>
                        <span class="path">{cls._escape(ident.get('file_path'))}</span>
                    </td>
                    <td>{cls._escape(ident.get('file_format'))}<br><span class="muted">{cls._escape(ident.get('provenance_type'))}</span></td>
                    <td>{cls._escape(crs_str)}<br><span class="muted">Đơn vị: {cls._escape(srs.get('units'))}</span></td>
                    <td>{cls._render_stats_summary(rec)}</td>
                    <td><span class="badge {badge_cls}">{status_label}</span></td>
                    <td>{cls._render_checks(checks)}</td>
                </tr>
                """
            )
    @classmethod
    def generate_html(cls, report_data: dict) -> str:
        """Tạo chuỗi HTML hoàn chỉnh từ dict báo cáo batch."""
        summary = report_data.get("batch_summary", {})
        datasets = report_data.get("datasets", [])
        unsupported = summary.get("unsupported_files", [])

        rows_html = []
        for idx, rec in enumerate(datasets, start=1):
            ident = rec.get("identification", {})
            srs = rec.get("spatial_reference", {})
            status_label, badge_cls = cls._determine_status(rec)

            layer_str = ident.get("layer_name") or "(Raster)"
            crs_str = srs.get("epsg_code") or srs.get("crs_name") or "Thiếu CRS"

            rows_html.append(
                f"""
                <tr>
                    <td>{idx}</td>
                    <td>
                        <strong>{cls._escape(ident.get('dataset_name'))}</strong><br>
                        <span class="muted">Layer: {cls._escape(layer_str)}</span><br>
                        <span class="path">{cls._escape(ident.get('file_path'))}</span>
                    </td>
                    <td>{cls._escape(ident.get('file_format'))}<br><span class="muted">{cls._escape(ident.get('provenance_type'))}</span></td>
                    <td>{cls._escape(crs_str)}<br><span class="muted">Đơn vị: {cls._escape(srs.get('units'))}</span></td>
                    <td>{cls._render_stats_summary(rec)}</td>
                    <td><span class="badge {badge_cls}">{status_label}</span></td>
                    <td>{cls._render_checks(rec.get('quality', {}).get('checks', []))}</td>
                </tr>
                """
            )

        if not rows_html:
            rows_html.append(
                '<tr><td colspan="7" style="text-align:center;">Không có bản ghi dữ liệu GIS nào.</td></tr>'
            )

        unsupported_html = ""
        if unsupported:
            li_items = "".join(f"<li>{cls._escape(p)}</li>" for p in unsupported)
            unsupported_html = f"""
            <section class="card">
                <h2>Tệp không thuộc định dạng GIS hỗ trợ ({len(unsupported)})</h2>
                <ul class="check-list">{li_items}</ul>
            </section>
            """

        return f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Báo cáo Metadata &amp; Chất lượng GIS Mỏ Lộ Thiên</title>
    <style>
        body {{ font-family: "Segoe UI", Arial, sans-serif; margin: 0; padding: 24px; background: #f4f6f9; color: #1f2937; }}
        header {{ background: #1e3a5f; color: #fff; padding: 20px 24px; border-radius: 10px; margin-bottom: 20px; }}
        header h1 {{ margin: 0 0 6px 0; font-size: 22px; }}
        header p {{ margin: 0; font-size: 13px; opacity: 0.9; }}
        .summary-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 20px; }}
        .stat-box {{ background: #fff; padding: 16px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
        .stat-box .label {{ font-size: 12px; color: #6b7280; text-transform: uppercase; }}
        .stat-box .value {{ font-size: 24px; font-weight: 700; margin-top: 4px; color: #111827; }}
        .card {{ background: #fff; padding: 20px; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); margin-bottom: 20px; overflow-x: auto; }}
        .card h2 {{ margin-top: 0; font-size: 17px; color: #1e3a5f; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
        th, td {{ border-bottom: 1px solid #e5e7eb; padding: 10px 12px; text-align: left; vertical-align: top; }}
        th {{ background: #f9fafb; font-weight: 600; color: #374151; }}
        .muted {{ color: #6b7280; font-size: 12px; }}
        .path {{ color: #4b5563; font-size: 11px; word-break: break-all; }}
        .badge {{ display: inline-block; padding: 3px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; white-space: nowrap; }}
        .badge-pass {{ background: #dcfce7; color: #166534; }}
        .badge-info {{ background: #dbeafe; color: #1e40af; }}
        .badge-warning {{ background: #fef3c7; color: #92400e; }}
        .badge-error {{ background: #fee2e2; color: #991b1b; }}
        .check-list {{ margin: 0; padding-left: 18px; }}
        .check-list li {{ margin-bottom: 4px; }}
    </style>
</head>
<body>
    <header>
        <h1>Báo cáo Metadata &amp; Đánh giá Chất lượng Dữ liệu GIS Mỏ Lộ Thiên</h1>
        <p>Thư mục nguồn: {cls._escape(summary.get('input_directory'))} | Thời gian xuất: {cls._escape(summary.get('generated_at'))} | Schema v{cls._escape(report_data.get('schema_version'))}</p>
    </header>

    <section class="summary-grid">
        <div class="stat-box"><div class="label">Tổng tệp GIS quét</div><div class="value">{cls._escape(summary.get('total_files_scanned', 0))}</div></div>
        <div class="stat-box"><div class="label">Tổng bản ghi</div><div class="value">{cls._escape(summary.get('total_records', 0))}</div></div>
        <div class="stat-box"><div class="label">Bản ghi Vector</div><div class="value">{cls._escape(summary.get('vector_records', 0))}</div></div>
        <div class="stat-box"><div class="label">Bản ghi Raster</div><div class="value">{cls._escape(summary.get('raster_records', 0))}</div></div>
        <div class="stat-box"><div class="label">Bản ghi lỗi (ERROR)</div><div class="value" style="color:#991b1b;">{cls._escape(summary.get('error_records', 0))}</div></div>
    </section>

    <section class="card">
        <h2>Chi tiết Metadata &amp; Kết quả Kiểm tra Chất lượng (QA)</h2>
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <th>Tập dữ liệu / Lớp</th>
                    <th>Định dạng</th>
                    <th>Hệ tọa độ (CRS)</th>
                    <th>Thông số kỹ thuật</th>
                    <th>Trạng thái</th>
                    <th>Chi tiết cảnh báo / lỗi QA</th>
                </tr>
            </thead>
            <tbody>
                {"".join(rows_html)}
            </tbody>
        </table>
    </section>
    {unsupported_html}
</body>
</html>
"""

    @classmethod
    def generate_from_json_file(cls, json_path: str, html_output_path: str) -> str:
        """Đọc tệp JSON tổng hợp và xuất ra tệp báo cáo HTML tĩnh."""
        with open(json_path, "r", encoding="utf-8") as f:
            report_data = json.load(f)
        return cls.save_html(report_data, html_output_path)

    @classmethod
    def save_html(cls, report_data: dict, html_output_path: str) -> str:
        """Ghi nội dung báo cáo HTML ra tệp đĩa."""
        html_content = cls.generate_html(report_data)
        parent_dir = os.path.dirname(html_output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(html_output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        return html_output_path
    @classmethod
    def generate_from_json_file(cls, json_path: str, html_output_path: str) -> str:
        """Đọc tệp JSON tổng hợp và xuất ra tệp báo cáo HTML tĩnh an toàn."""
        if not json_path or not os.path.isfile(json_path):
            raise FileNotFoundError(f"Không tìm thấy tệp JSON đầu vào: {json_path}")

        try:
            with open(json_path, "r", encoding="utf-8") as f:
                report_data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Tệp JSON đầu vào bị hỏng cú pháp ({json_path}): {e}") from e

        return cls.save_html(report_data, html_output_path)

    @classmethod
    def save_html(cls, report_data: dict, html_output_path: str) -> str:
        """Ghi nội dung báo cáo HTML ra tệp đĩa an toàn."""
        if not html_output_path or not isinstance(html_output_path, str) or os.path.isdir(html_output_path):
            raise IsADirectoryError(
                f"Đường dẫn báo cáo HTML phải là tên tệp .html, không phải thư mục: {html_output_path}"
            )

        html_content = cls.generate_html(report_data)
        parent_dir = os.path.dirname(html_output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(html_output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        return html_output_path

if __name__ == "__main__":
    sample_json = "tests/output/batch_metadata.json"
    sample_html = "tests/output/batch_report.html"
    if os.path.isfile(sample_json):
        HtmlReportGenerator.generate_from_json_file(sample_json, sample_html)
        print(f"Đã xuất báo cáo HTML tĩnh thành công ra: {sample_html}")