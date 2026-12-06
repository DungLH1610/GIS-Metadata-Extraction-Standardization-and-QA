from datetime import datetime
import json
import os
import sys
from typing import Optional
from src.vector_quality_checker import VectorQualityChecker
from src.raster_quality_checker import RasterQualityChecker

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

    def _build_batch_error_record(self, file_path: str, data_type: str, message: str) -> dict:
        """Tạo bản ghi lỗi chuẩn 6 khối khi phát sinh ngoại lệ bất ngờ lúc xử lý tệp."""
        dataset_name = os.path.splitext(os.path.basename(file_path))[0]
        ext = os.path.splitext(file_path)[1].lower().lstrip(".").upper() or "UNKNOWN"
        raw_record = {
            "schema_version": self.SCHEMA_VERSION,
            "identification": {
                "dataset_name": dataset_name,
                "layer_name": None,
                "file_path": file_path,
                "file_format": ext,
                "file_size_kb": 0,
                "provenance_type": self.provenance_type or "UNKNOWN",
                "source_url": None,
            },
            "spatial_reference": {
                "crs_name": None,
                "epsg_code": None,
                "wkt": None,
                "is_projected": False,
                "units": None,
            },
            "extent": {"xmin": None, "ymin": None, "xmax": None, "ymax": None},
            "schema": {"geometry_type": None, "has_z": None, "fields": []},
            "statistics": {
                "feature_count": None,
                "raster_width": None,
                "raster_height": None,
                "band_count": None,
                "pixel_resolution": None,
                "nodata_value": None,
                "min_value": None,
                "max_value": None,
            },
            "quality": {
                "missing_crs": True,
                "empty_geometry_count": 0,
                "invalid_geometry_count": 0,
                "null_attributes_count": 0,
                "duplicate_id_count": 0,
                "missing_georeference": data_type == "raster",
                "checks": [
                    {"rule_id": "B01", "status": "ERROR", "message": message}
                ],
            },
        }
        return MetadataNormalizer.normalize(raw_record, data_type=data_type)

    def _validate_input_dir(self) -> None:
        """Kiểm tra thư mục đầu vào tồn tại và đúng là thư mục."""
        if not self.input_dir or not os.path.exists(self.input_dir):
            raise FileNotFoundError(f"Thư mục đầu vào không tồn tại: {self.input_dir}")
        if not os.path.isdir(self.input_dir):
            raise NotADirectoryError(
                f"Đường dẫn đầu vào phải là thư mục, không phải tệp: {self.input_dir}"
            )

    def run(self) -> dict:
        """Chạy quét đệ quy toàn bộ thư mục với cơ chế cô lập lỗi từng tệp."""
        self._validate_input_dir()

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
                    try:
                        kwargs = {"provenance_type": self.provenance_type} if self.provenance_type else {}
                        raw_records = VectorMetadataExtractor(full_path, **kwargs).extract()
                        if raw_records and not self._has_error(raw_records[0]):
                            raw_records = VectorQualityChecker(full_path).apply_to_records(raw_records)
                        for rec in raw_records:
                            norm = MetadataNormalizer.normalize(rec, data_type="vector")
                            datasets.append(norm)
                            if self._has_error(norm):
                                error_records += 1
                            else:
                                vector_records += 1
                    except Exception as e:
                        datasets.append(
                            self._build_batch_error_record(
                                full_path, "vector", f"Lỗi không mong muốn khi xử lý Vector: {e}"
                            )
                        )
                        error_records += 1

                elif ext in self.RASTER_EXTENSIONS:
                    total_files_scanned += 1
                    try:
                        kwargs = {"provenance_type": self.provenance_type} if self.provenance_type else {}
                        raw_record = RasterMetadataExtractor(full_path, **kwargs).extract()
                        if not self._has_error(raw_record):
                            raw_record = RasterQualityChecker(full_path).apply_to_record(raw_record)
                        norm = MetadataNormalizer.normalize(raw_record, data_type="raster")
                        datasets.append(norm)
                        if self._has_error(norm):
                            error_records += 1
                        else:
                            raster_records += 1
                    except Exception as e:
                        datasets.append(
                            self._build_batch_error_record(
                                full_path, "raster", f"Lỗi không mong muốn khi xử lý Raster: {e}"
                            )
                        )
                        error_records += 1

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