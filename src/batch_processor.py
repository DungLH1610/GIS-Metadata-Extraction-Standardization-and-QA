from datetime import datetime
import json
import os
import sys
from typing import Optional

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.normalizer import MetadataNormalizer
from src.raster_extractor import RasterMetadataExtractor
from src.vector_extractor import VectorMetadataExtractor


class BatchMetadataProcessor:
    """Quét thư mục, trích xuất, chuẩn hóa và xuất JSON tổng hợp cho dữ liệu GIS."""

    SCHEMA_VERSION = "1.0"
    VECTOR_EXTENSIONS = {".gpkg", ".shp", ".geojson"}
    RASTER_EXTENSIONS = {".tif", ".tiff"}
    IGNORED_SIDECAR_EXTENSIONS = {
        ".shx", ".dbf", ".prj", ".cpg", ".qmd", ".sbn", ".sbx",
        ".qpj", ".fix", ".ovr", ".tfw", ".xml", ".gpkg-shm", ".gpkg-wal",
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

    def run(self) -> dict:
        """Chạy quét đệ quy toàn bộ thư mục và trả về dict tổng hợp chuẩn JSON."""
        datasets = []
        unsupported_files = []
        total_files_scanned = 0
        vector_records = 0
        raster_records = 0
        error_records = 0

        for root, _, files in os.walk(self.input_dir):
            for filename in sorted(files):
                full_path = os.path.join(root, filename)
                ext = os.path.splitext(filename)[1].lower()

                if self._is_ignored_sidecar(filename, ext):
                    continue

                if ext in self.VECTOR_EXTENSIONS:
                    total_files_scanned += 1
                    kwargs = {"provenance_type": self.provenance_type} if self.provenance_type else {}
                    raw_records = VectorMetadataExtractor(full_path, **kwargs).extract()
                    for rec in raw_records:
                        norm = MetadataNormalizer.normalize(rec, data_type="vector")
                        datasets.append(norm)
                        if self._has_error(norm):
                            error_records += 1
                        else:
                            vector_records += 1

                elif ext in self.RASTER_EXTENSIONS:
                    total_files_scanned += 1
                    kwargs = {"provenance_type": self.provenance_type} if self.provenance_type else {}
                    raw_record = RasterMetadataExtractor(full_path, **kwargs).extract()
                    norm = MetadataNormalizer.normalize(raw_record, data_type="raster")
                    datasets.append(norm)
                    if self._has_error(norm):
                        error_records += 1
                    else:
                        raster_records += 1

                else:
                    unsupported_files.append(full_path.replace("\\", "/"))

        return {
            "schema_version": self.SCHEMA_VERSION,
            "batch_summary": {
                "input_directory": self.input_dir.replace("\\", "/"),
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "total_files_scanned": total_files_scanned,
                "total_records": len(datasets),
                "vector_records": vector_records,
                "raster_records": raster_records,
                "error_records": error_records,
                "unsupported_files": unsupported_files,
            },
            "datasets": datasets,
        }

    def save_to_json(self, output_path: str) -> dict:
        """Chạy xử lý lô và lưu kết quả ra tệp JSON."""
        report = self.run()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        return report