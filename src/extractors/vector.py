import json
import math
import os
from typing import Optional

from osgeo import ogr

from src import constants
from src.records import build_record, error_record, quality_block
from src.spatial import crs_details

ogr.UseExceptions()


class VectorMetadataExtractor:
    """Trích xuất và chuẩn hóa metadata cho dữ liệu Vector (.gpkg, .shp, .geojson)."""

    SCHEMA_VERSION = constants.SCHEMA_VERSION
    SUPPORTED_EXTENSIONS = set(constants.VECTOR_EXTENSIONS)

    def __init__(
        self,
        file_path: str,
        provenance_type: str = "SYNTHETIC",
        source_url: Optional[str] = None,
    ):
        self.file_path = file_path
        self.provenance_type = provenance_type
        self.source_url = source_url

    def _build_error_record(self, rule_id: str, status: str, message: str) -> dict:
        """Tạo lỗi đọc tệp theo schema chung, giữ mặc định của extractor."""
        file_size_kb = (
            round(os.path.getsize(self.file_path) / 1024, 2)
            if os.path.isfile(self.file_path)
            else 0
        )
        return error_record(
            self.file_path,
            self.provenance_type,
            rule_id,
            status,
            message,
            source_url=self.source_url,
            schema_version=self.SCHEMA_VERSION,
            file_size_kb=file_size_kb,
            missing_georeference=False,
        )

    def _check_shapefile_sidecars(self) -> Optional[str]:
        """Kiểm tra các tệp phụ bắt buộc (.shx, .dbf) của Shapefile (luật RV06)."""
        base_path = os.path.splitext(self.file_path)[0]
        missing = [ext for ext in (".shx", ".dbf") if not os.path.isfile(base_path + ext)]
        if missing:
            return f"Thiếu tệp phụ bắt buộc của Shapefile: {', '.join(missing)}"
        return None

    def extract(self) -> list[dict]:
        """Đọc tệp vector an toàn, không crash khi gặp tệp lỗi hoặc không tồn tại."""
        # 1. Kiểm tra tệp tồn tại
        if not self.file_path or not os.path.isfile(self.file_path):
            return [
                self._build_error_record("B01", "ERROR", f"Không tìm thấy tệp: {self.file_path}")
            ]

        # 2. Kiểm tra định dạng hỗ trợ (luật B02)
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            return [
                self._build_error_record(
                    "B02",
                    "UNSUPPORTED",
                    f"Định dạng '{ext}' không thuộc nhóm Vector hỗ trợ (.gpkg, .shp, .geojson).",
                )
            ]

        # 3. Kiểm tra tệp phụ bắt buộc nếu là Shapefile (luật RV06)
        if ext == ".shp":
            sidecar_error = self._check_shapefile_sidecars()
            if sidecar_error:
                return [self._build_error_record("RV06", "ERROR", sidecar_error)]

        # 4. Mở tệp bằng GDAL/OGR trong try-except (luật B01)
        ds = None
        try:
            ds = ogr.Open(self.file_path)
            if ds is None:
                return [
                    self._build_error_record(
                        "B01", "ERROR", "GDAL/OGR không thể mở tệp (tệp có thể bị hỏng)."
                    )
                ]

            driver_name = ds.GetDriver().GetName()
            file_size_kb = round(os.path.getsize(self.file_path) / 1024, 2)
            dataset_name = os.path.splitext(os.path.basename(self.file_path))[0]

            layer_count = ds.GetLayerCount()
            if layer_count == 0:
                return [
                    self._build_error_record(
                        "B01", "WARNING", "Tệp hợp lệ nhưng không chứa layer nào."
                    )
                ]

            results = []
            for i in range(layer_count):
                layer = ds.GetLayerByIndex(i)
                if layer is None:
                    continue
                results.append(self._extract_layer(layer, dataset_name, driver_name, file_size_kb))
            return results

        except Exception as e:
            return [self._build_error_record("B01", "ERROR", f"Lỗi khi đọc tệp vector: {str(e)}")]
        finally:
            ds = None  # Luôn giải phóng tài nguyên tệp

    def _extract_layer(
        self, layer, dataset_name: str, driver_name: str, file_size_kb: float
    ) -> dict:
        """Trích xuất metadata từng layer, xử lý an toàn trường hợp thiếu CRS hoặc layer rỗng."""
        checks = []

        # 1. Loại hình học & tọa độ Z
        try:
            geom_type_code = layer.GetGeomType()
            geom_type_name = ogr.GeometryTypeToName(geom_type_code)
            has_z = ogr.GT_HasZ(geom_type_code) == 1
        except Exception:
            geom_type_name = None
            has_z = None

        # 2. Hệ tọa độ (CRS) - nếu thiếu giữ None, ghi cảnh báo R01
        srs = layer.GetSpatialRef()
        spatial_reference = crs_details(srs)
        if not srs:
            checks.append(
                {
                    "rule_id": "R01",
                    "status": "WARNING",
                    "message": "Layer không khai báo hệ tọa độ (CRS).",
                }
            )

        # 3. Phạm vi không gian - bắt lỗi nếu layer rỗng hoặc tọa độ vô cực
        xmin = ymin = xmax = ymax = None
        try:
            if layer.GetFeatureCount() > 0:
                raw_xmin, raw_xmax, raw_ymin, raw_ymax = layer.GetExtent()
                coords = (raw_xmin, raw_ymin, raw_xmax, raw_ymax)
                if all(math.isfinite(v) and abs(v) < 1e300 for v in coords):
                    xmin, ymin, xmax, ymax = coords
        except Exception:
            xmin = ymin = xmax = ymax = None

        # 4. Danh sách trường thuộc tính
        fields = []
        layer_defn = layer.GetLayerDefn()
        if layer_defn:
            for idx in range(layer_defn.GetFieldCount()):
                field_defn = layer_defn.GetFieldDefn(idx)
                fields.append(
                    {
                        "name": field_defn.GetName(),
                        "type": field_defn.GetTypeName(),
                    }
                )

        # 5. Số lượng đối tượng
        try:
            feature_count = layer.GetFeatureCount()
        except Exception:
            feature_count = None

        record = build_record(
            self.file_path,
            self.provenance_type,
            self.source_url,
            schema_version=self.SCHEMA_VERSION,
            dataset_name=dataset_name,
            layer_name=layer.GetName(),
            file_format=driver_name,
            file_size_kb=file_size_kb,
        )
        record["spatial_reference"] = spatial_reference
        record["extent"] = {"xmin": xmin, "ymin": ymin, "xmax": xmax, "ymax": ymax}
        record["schema"] = {"geometry_type": geom_type_name, "has_z": has_z, "fields": fields}
        record["statistics"]["feature_count"] = feature_count
        record["quality"] = quality_block(missing_crs=srs is None, checks=checks)
        return record

    def save_to_json(self, output_path: str) -> None:
        """Xuất kết quả trích xuất ra tệp JSON an toàn."""
        data = self.extract()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Thử nghiệm nhanh cả tệp chuẩn và các tình huống lỗi (không crash)
    test_cases = [
        "tests/test_data/test_1.gpkg",
        "tests/test_data/khong_ton_tai.gpkg",
        "metadata_schema_template.json",
    ]
    for path in test_cases:
        result = VectorMetadataExtractor(path).extract()
        print(
            f"File: {path} -> Số bản ghi: {len(result)} | Checks: {result[0]['quality']['checks']}"
        )
