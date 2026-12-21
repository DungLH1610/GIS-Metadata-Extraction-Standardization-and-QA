import json
import math
import os
from typing import Optional
from osgeo import gdal

gdal.UseExceptions()


class RasterMetadataExtractor:
    """Trích xuất và chuẩn hóa metadata cho dữ liệu Raster (GeoTIFF)."""

    SCHEMA_VERSION = "1.0"
    SUPPORTED_EXTENSIONS = {".tif", ".tiff"}

    def __init__(
        self,
        file_path: str,
        provenance_type: str = "PUBLIC_ORIGINAL",
        source_url: Optional[str] = None,
    ):
        self.file_path = file_path
        self.provenance_type = provenance_type
        self.source_url = source_url

    def _build_error_record(self, rule_id: str, status: str, message: str) -> dict:
        """Tạo bản ghi chuẩn schema khi gặp lỗi đọc tệp để không làm sập chương trình."""
        dataset_name = os.path.splitext(os.path.basename(self.file_path))[0]
        ext = os.path.splitext(self.file_path)[1].lower()
        file_size_kb = (
            round(os.path.getsize(self.file_path) / 1024, 2)
            if os.path.isfile(self.file_path)
            else 0
        )

        return {
            "schema_version": self.SCHEMA_VERSION,
            "identification": {
                "dataset_name": dataset_name,
                "layer_name": None,
                "file_path": self.file_path,
                "file_format": ext.lstrip(".").upper() if ext else "UNKNOWN",
                "file_size_kb": file_size_kb,
                "provenance_type": self.provenance_type,
                "source_url": self.source_url,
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
                "data_type": None,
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
                "missing_georeference": True,
                "checks": [
                    {"rule_id": rule_id, "status": status, "message": message}
                ],
            },
        }

    def extract(self) -> dict:
        """Đọc tệp GeoTIFF an toàn, không crash khi gặp tệp lỗi hoặc không tồn tại."""
        # 1. Kiểm tra tệp tồn tại (luật B01)
        if not self.file_path or not os.path.isfile(self.file_path):
            return self._build_error_record(
                "B01", "ERROR", f"Không tìm thấy tệp: {self.file_path}"
            )

        # 2. Kiểm tra định dạng hỗ trợ (luật B02)
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            return self._build_error_record(
                "B02",
                "UNSUPPORTED",
                f"Định dạng '{ext}' không thuộc nhóm Raster hỗ trợ (.tif, .tiff).",
            )

        # 3. Mở và đọc tệp bằng GDAL trong try-except
        ds = None
        try:
            ds = gdal.Open(self.file_path, gdal.GA_ReadOnly)
            if ds is None:
                return self._build_error_record(
                    "B01", "ERROR", "GDAL không thể mở tệp (tệp có thể bị hỏng)."
                )

            driver_name = ds.GetDriver().ShortName
            file_size_kb = round(os.path.getsize(self.file_path) / 1024, 2)
            dataset_name = os.path.splitext(os.path.basename(self.file_path))[0]
            width = ds.RasterXSize
            height = ds.RasterYSize
            band_count = ds.RasterCount

            if width <= 0 or height <= 0 or band_count <= 0:
                return self._build_error_record(
                    "RR03",
                    "WARNING",
                    f"Kích thước ảnh hoặc số band bất thường ({width}x{height}, bands={band_count}).",
                )

            checks = []

            # 4. Hệ tọa độ (CRS) - nếu thiếu giữ None, ghi cảnh báo R01
            srs = ds.GetSpatialRef()
            if srs:
                crs_name = srs.GetName()
                auth_name = srs.GetAuthorityName(None)
                auth_code = srs.GetAuthorityCode(None)
                epsg_code = f"{auth_name}:{auth_code}" if auth_name and auth_code else None
                wkt = srs.ExportToWkt()
                is_projected = srs.IsProjected() == 1
                units = (
                    srs.GetLinearUnitsName()
                    if is_projected
                    else srs.GetAngularUnitsName()
                )
            else:
                crs_name = epsg_code = wkt = units = None
                is_projected = False
                checks.append(
                    {
                        "rule_id": "R01",
                        "status": "WARNING",
                        "message": "Tệp Raster không khai báo hệ tọa độ (CRS).",
                    }
                )

            # 5. GeoTransform -> Độ phân giải [res_x, res_y] dương & Extent (luật RR01)
            gt = ds.GetGeoTransform()
            missing_georeference = (gt == (0.0, 1.0, 0.0, 0.0, 0.0, 1.0)) and (
                srs is None
            )

            if missing_georeference:
                pixel_resolution = None
                xmin = ymin = xmax = ymax = None
                checks.append(
                    {
                        "rule_id": "RR01",
                        "status": "WARNING",
                        "message": "Tệp Raster thiếu tham chiếu địa lý (GeoTransform).",
                    }
                )
            else:
                pixel_resolution = [round(abs(gt[1]), 4), round(abs(gt[5]), 4)]
                x1, y1 = gt[0], gt[3]
                x2 = gt[0] + width * gt[1]
                y2 = gt[3] + height * gt[5]
                xmin, xmax = round(min(x1, x2), 4), round(max(x1, x2), 4)
                ymin, ymax = round(min(y1, y2), 4), round(max(y1, y2), 4)

            # 6. Thống kê Band 1 - bắt lỗi an toàn nếu ảnh toàn NoData / NaN
            band = ds.GetRasterBand(1)
            data_type = gdal.GetDataTypeName(band.DataType) if band is not None else None
            nodata_value = band.GetNoDataValue()
            min_value = max_value = None
            try:
                min_val, max_val = band.ComputeRasterMinMax(False)
                if not math.isnan(min_val) and not math.isnan(max_val):
                    min_value = round(float(min_val), 4)
                    max_value = round(float(max_val), 4)
            except Exception:
                min_value = max_value = None

            return {
                "schema_version": self.SCHEMA_VERSION,
                "identification": {
                    "dataset_name": dataset_name,
                    "layer_name": None,
                    "file_path": self.file_path,
                    "file_format": driver_name,
                    "file_size_kb": file_size_kb,
                    "provenance_type": self.provenance_type,
                    "source_url": self.source_url,
                },
                "spatial_reference": {
                    "crs_name": crs_name,
                    "epsg_code": epsg_code,
                    "wkt": wkt,
                    "is_projected": is_projected,
                    "units": units,
                },
                "extent": {
                    "xmin": xmin,
                    "ymin": ymin,
                    "xmax": xmax,
                    "ymax": ymax,
                },
                "schema": {
                    "geometry_type": None,
                    "has_z": None,
                    "fields": [],
                },
                "statistics": {
                    "feature_count": None,
                    "raster_width": width,
                    "raster_height": height,
                    "band_count": band_count,
                    "data_type": data_type,
                    "pixel_resolution": pixel_resolution,
                    "nodata_value": nodata_value,
                    "min_value": min_value,
                    "max_value": max_value,
                },
                "quality": {
                    "missing_crs": srs is None,
                    "empty_geometry_count": 0,
                    "invalid_geometry_count": 0,
                    "null_attributes_count": 0,
                    "duplicate_id_count": 0,
                    "missing_georeference": missing_georeference,
                    "checks": checks,
                },
            }

        except Exception as e:
            return self._build_error_record(
                "B01", "ERROR", f"Lỗi khi đọc tệp raster: {str(e)}"
            )
        finally:
            ds = None  # Luôn giải phóng tài nguyên tệp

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
        "tests/test_data/dem_khu_mo.tif",
        "tests/test_data/khong_ton_tai.tif",
        "tests/test_data/Synthetic_OpenPit_v1.gpkg",
        "tests/test_data/corrupt.tif",
    ]
    for path in test_cases:
        result = RasterMetadataExtractor(path).extract()
        print(
            f"File: {path} -> Format: {result['identification']['file_format']} "
            f"| Checks: {result['quality']['checks']}"
        )