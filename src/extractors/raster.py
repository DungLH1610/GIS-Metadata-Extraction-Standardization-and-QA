import json
import math
import os
from typing import Optional

from osgeo import gdal

from src import constants
from src.records import build_record, error_record, quality_block
from src.spatial import crs_details, pixel_size, raster_bounds

gdal.UseExceptions()


class RasterMetadataExtractor:
    """Trích xuất và chuẩn hóa metadata cho dữ liệu Raster (GeoTIFF)."""

    SCHEMA_VERSION = constants.SCHEMA_VERSION
    SUPPORTED_EXTENSIONS = set(constants.RASTER_EXTENSIONS)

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
            missing_georeference=True,
        )

    def extract(self) -> dict:
        """Đọc tệp GeoTIFF an toàn, không crash khi gặp tệp lỗi hoặc không tồn tại."""
        # 1. Kiểm tra tệp tồn tại (luật B01)
        if not self.file_path or not os.path.isfile(self.file_path):
            return self._build_error_record("B01", "ERROR", f"Không tìm thấy tệp: {self.file_path}")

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
            spatial_reference = crs_details(srs)
            if not srs:
                checks.append(
                    {
                        "rule_id": "R01",
                        "status": "WARNING",
                        "message": "Tệp Raster không khai báo hệ tọa độ (CRS).",
                    }
                )

            # 5. GeoTransform -> Độ phân giải [res_x, res_y] dương & Extent (luật RR01)
            gt = ds.GetGeoTransform(can_return_null=True)
            missing_georeference = gt is None

            if missing_georeference:
                pixel_resolution = None
                extent = dict.fromkeys(("xmin", "ymin", "xmax", "ymax"))
                checks.append(
                    {
                        "rule_id": "RR01",
                        "status": "WARNING",
                        "message": "Tệp Raster thiếu tham chiếu địa lý (GeoTransform).",
                    }
                )
            else:
                pixel_resolution = [round(value, 4) for value in pixel_size(gt)]
                extent = raster_bounds(gt, width, height)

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

            record = build_record(
                self.file_path,
                self.provenance_type,
                self.source_url,
                schema_version=self.SCHEMA_VERSION,
                dataset_name=dataset_name,
                file_format=driver_name,
                file_size_kb=file_size_kb,
            )
            record["spatial_reference"] = spatial_reference
            record["extent"] = extent
            record["statistics"].update(
                raster_width=width,
                raster_height=height,
                band_count=band_count,
                data_type=data_type,
                pixel_resolution=pixel_resolution,
                nodata_value=nodata_value,
                min_value=min_value,
                max_value=max_value,
            )
            record["quality"] = quality_block(
                missing_crs=srs is None,
                missing_georeference=missing_georeference,
                checks=checks,
            )
            return record

        except Exception as e:
            return self._build_error_record("B01", "ERROR", f"Lỗi khi đọc tệp raster: {str(e)}")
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
