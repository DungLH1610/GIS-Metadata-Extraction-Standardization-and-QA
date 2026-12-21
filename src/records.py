"""Tạo các khối metadata độc lập; giữ schema dict và giá trị mặc định cũ."""

import os
from typing import Any

from src.constants import SCHEMA_VERSION


def quality_block(**values: Any) -> dict[str, Any]:
    """Mỗi lần gọi có danh sách checks riêng, không dùng mẫu mutable chung."""
    quality = {
        "missing_crs": False,
        "empty_geometry_count": 0,
        "invalid_geometry_count": 0,
        "null_attributes_count": 0,
        "duplicate_id_count": 0,
        "missing_georeference": False,
        "checks": [],
    }
    quality.update(values)
    return quality


def build_record(
    file_path: str,
    provenance_type: str,
    source_url: str | None = None,
    *,
    schema_version: str = SCHEMA_VERSION,
    dataset_name: str | None = None,
    layer_name: str | None = None,
    file_format: str | None = None,
    file_size_kb: float = 0,
) -> dict[str, Any]:
    """Tạo record sáu khối; caller điền các giá trị đã đọc được từ GIS."""
    return {
        "schema_version": schema_version,
        "identification": {
            "dataset_name": dataset_name
            if dataset_name is not None
            else os.path.splitext(os.path.basename(file_path))[0],
            "layer_name": layer_name,
            "file_path": file_path,
            "file_format": file_format
            or os.path.splitext(file_path)[1].lstrip(".").upper()
            or "UNKNOWN",
            "file_size_kb": file_size_kb,
            "provenance_type": provenance_type,
            "source_url": source_url,
        },
        "spatial_reference": {
            "crs_name": None,
            "epsg_code": None,
            "wkt": None,
            "is_projected": False,
            "units": None,
        },
        "extent": dict.fromkeys(("xmin", "ymin", "xmax", "ymax")),
        "schema": {"geometry_type": None, "has_z": None, "fields": []},
        "statistics": dict.fromkeys(
            (
                "feature_count",
                "raster_width",
                "raster_height",
                "band_count",
                "data_type",
                "pixel_resolution",
                "nodata_value",
                "min_value",
                "max_value",
            )
        ),
        "quality": quality_block(),
    }


def error_record(
    file_path: str,
    provenance_type: str,
    rule_id: str,
    status: str,
    message: str,
    *,
    source_url: str | None = None,
    schema_version: str = SCHEMA_VERSION,
    file_size_kb: float = 0,
    missing_georeference: bool = False,
) -> dict[str, Any]:
    """Tạo lỗi đọc tệp; caller quyết định kích thước và loại georeference."""
    record = build_record(
        file_path,
        provenance_type,
        source_url,
        schema_version=schema_version,
        file_size_kb=file_size_kb,
    )
    record["quality"] = quality_block(
        missing_crs=True,
        missing_georeference=missing_georeference,
        checks=[{"rule_id": rule_id, "status": status, "message": message}],
    )
    return record
