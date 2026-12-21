import argparse
import os
import sys
from typing import Optional

if __package__ in (None, ""):
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.batch_processor import BatchMetadataProcessor
from src.reports.html import HtmlReportGenerator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="openpit-gis-meta",
        description="Công cụ CLI tự động trích rút và chuẩn hóa metadata GIS mỏ lộ thiên.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Đường dẫn thư mục chứa dữ liệu GIS đầu vào.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Đường dẫn tệp JSON đầu ra (ví dụ: output/batch_metadata.json).",
    )
    parser.add_argument(
        "--provenance",
        choices=["SYNTHETIC", "PUBLIC_ORIGINAL", "PUBLIC_DERIVED"],
        default=None,
        help="(Tùy chọn) Gán nhãn nguồn gốc chung cho toàn bộ lô dữ liệu.",
    )
    parser.add_argument(
        "--html",
        default=None,
        help="(Tùy chọn) Đường dẫn tệp báo cáo HTML tĩnh đầu ra (ví dụ: output/report.html).",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        processor = BatchMetadataProcessor(
            input_dir=args.input,
            provenance_type=args.provenance,
        )
        report = processor.save_to_json(args.output)
        if args.html:
            HtmlReportGenerator.save_html(report, args.html)
            print(f"Báo cáo HTML      : {args.html}")
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError, PermissionError) as e:
        print(f"[LỖI ĐƯỜNG DẪN] {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"[LỖI DỮ LIỆU JSON] {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"[LỖI HỆ THỐNG] Quá trình xử lý gặp sự cố: {e}", file=sys.stderr)
        return 1

    summary = report["batch_summary"]
    print("=== HOÀN TẤT XỬ LÝ BATCH METADATA ===")
    print(f"Thư mục đầu vào   : {summary['input_directory']}")
    print(f"Tệp JSON đầu ra   : {args.output}")
    print(f"Tổng tệp GIS quét : {summary['total_files_scanned']}")
    print(
        f"Tổng bản ghi      : {summary['total_records']} "
        f"(Vector: {summary['vector_records']}, Raster: {summary['raster_records']}, Lỗi: {summary['error_records']})"
    )
    print(f"Tệp không hỗ trợ  : {len(summary['unsupported_files'])}")
    if summary["total_files_scanned"] == 0:
        print("[CẢNH BÁO] Không tìm thấy tệp GIS hợp lệ nào trong thư mục đầu vào.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
