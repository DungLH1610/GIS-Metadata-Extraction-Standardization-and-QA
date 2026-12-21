import json
import os
from datetime import datetime
from typing import Optional

from src import constants
from src.extractors.raster import RasterMetadataExtractor
from src.extractors.vector import VectorMetadataExtractor
from src.normalizer import MetadataNormalizer
from src.quality.raster import RasterQualityChecker
from src.quality.vector import VectorQualityChecker
from src.records import error_record


class BatchMetadataProcessor:
    """Quét thư mục, trích xuất, chuẩn hóa và xuất JSON tổng hợp cho dữ liệu GIS."""

    SCHEMA_VERSION = constants.SCHEMA_VERSION
    VECTOR_EXTENSIONS = set(constants.VECTOR_EXTENSIONS)
    RASTER_EXTENSIONS = set(constants.RASTER_EXTENSIONS)
    IGNORED_SIDECAR_EXTENSIONS = {
        ".shx",
        ".dbf",
        ".prj",
        ".cpg",
        ".qmd",
        ".sbn",
        ".sbx",
        ".qpj",
        ".fix",
        ".ovr",
        ".tfw",
        ".xml",
        ".gpkg-shm",
        ".gpkg-wal",
    }

    def __init__(
        self,
        input_dir: str,
        provenance_type: Optional[str] = None,
    ):
        self.input_dir = input_dir
        self.provenance_type = provenance_type

    def _is_ignored_sidecar(self, filename: str, ext: str) -> bool:
        """Bỏ qua âm thầm các tệp phụ đi kèm của Shapefile / QGIS / GDAL."""
        return ext in self.IGNORED_SIDECAR_EXTENSIONS or filename.lower().endswith(".aux.xml")

    def _has_error(self, record: dict) -> bool:
        """Kiểm tra bản ghi có chứa lỗi nghiêm trọng (status == ERROR) hay không."""
        checks = record.get("quality", {}).get("checks", [])
        return any(c.get("status") == "ERROR" for c in checks)

    def _build_batch_error_record(self, file_path: str, data_type: str, message: str) -> dict:
        """Tạo lỗi batch bằng factory chung, giữ ngoại lệ schema của API cũ."""
        raw_record = error_record(
            file_path,
            self.provenance_type or "UNKNOWN",
            "B01",
            "ERROR",
            message,
            schema_version=self.SCHEMA_VERSION,
            missing_georeference=data_type == "raster",
        )
        # Bản ghi lỗi batch cũ không có statistics.data_type; giữ nguyên hợp đồng.
        raw_record["statistics"].pop("data_type")
        return MetadataNormalizer.normalize(raw_record, data_type=data_type)

    def _validate_input_dir(self) -> None:
        """Kiểm tra thư mục đầu vào tồn tại và đúng là thư mục."""
        if not self.input_dir or not os.path.exists(self.input_dir):
            raise FileNotFoundError(f"Thư mục đầu vào không tồn tại: {self.input_dir}")
        if not os.path.isdir(self.input_dir):
            raise NotADirectoryError(
                f"Đường dẫn đầu vào phải là thư mục, không phải tệp: {self.input_dir}"
            )

    def _iter_files(self):
        """Duyệt tệp theo thứ tự cũ, bỏ sidecar trước khi phân tuyến."""
        for root, _, files in os.walk(self.input_dir):
            for filename in sorted(files):
                ext = os.path.splitext(filename)[1].lower()
                if not self._is_ignored_sidecar(filename, ext):
                    yield os.path.join(root, filename), ext

    def _extract_records(self, file_path: str, data_type: str) -> list[dict]:
        """Trích metadata rồi ghép QA, giữ mặc định provenance từng extractor."""
        kwargs = {"provenance_type": self.provenance_type} if self.provenance_type else {}
        if data_type == "vector":
            records = VectorMetadataExtractor(file_path, **kwargs).extract()
            if records and not self._has_error(records[0]):
                records = VectorQualityChecker(file_path).apply_to_records(records)
            return records
        record = RasterMetadataExtractor(file_path, **kwargs).extract()
        if not self._has_error(record):
            record = RasterQualityChecker(file_path).apply_to_record(record)
        return [record]

    def _process_file(self, file_path: str, data_type: str):
        """Chuẩn hóa lần lượt để giữ các layer trước nếu layer sau phát sinh lỗi."""
        for record in self._extract_records(file_path, data_type):
            yield MetadataNormalizer.normalize(record, data_type=data_type)

    def run(self) -> dict:
        """Điều phối quét lô và đếm record; lỗi QA không làm dừng tệp kế tiếp."""
        self._validate_input_dir()
        datasets = []
        unsupported_files = []
        total_files_scanned = 0
        counts = {"vector": 0, "raster": 0, "error": 0}
        for full_path, ext in self._iter_files():
            if ext in self.VECTOR_EXTENSIONS:
                data_type = "vector"
            elif ext in self.RASTER_EXTENSIONS:
                data_type = "raster"
            else:
                unsupported_files.append(full_path.replace("\\", "/"))
                continue
            total_files_scanned += 1
            try:
                for record in self._process_file(full_path, data_type):
                    datasets.append(record)
                    counts["error" if self._has_error(record) else data_type] += 1
            except Exception as exc:
                # Bao cả bước đếm trạng thái, cùng ranh giới cô lập lỗi trước refactor.
                datasets.append(
                    self._build_batch_error_record(
                        full_path,
                        data_type,
                        f"Lỗi không mong muốn khi xử lý {data_type.title()}: {exc}",
                    )
                )
                counts["error"] += 1
        return {
            "schema_version": self.SCHEMA_VERSION,
            "batch_summary": {
                "input_directory": self.input_dir.replace("\\", "/"),
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "total_files_scanned": total_files_scanned,
                "total_records": len(datasets),
                "vector_records": counts["vector"],
                "raster_records": counts["raster"],
                "error_records": counts["error"],
                "unsupported_files": unsupported_files,
            },
            "datasets": datasets,
        }

    def save_to_json(self, output_path: str) -> dict:
        """Chạy xử lý lô và lưu kết quả ra tệp JSON chuẩn (chặn NaN/Infinity)."""
        if not output_path or os.path.isdir(output_path):
            raise IsADirectoryError(
                f"Đường dẫn đầu ra phải là tên tệp JSON, không phải thư mục: {output_path}"
            )

        report = self.run()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
        return report
