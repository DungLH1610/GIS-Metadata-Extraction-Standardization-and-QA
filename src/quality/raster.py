import json
import os

import numpy as np
from osgeo import gdal

from src import constants
from src.records import quality_block
from src.spatial import pixel_size

gdal.UseExceptions()


class RasterQualityChecker:
    """Kiểm tra chất lượng dữ liệu Raster (GeoTIFF) theo bộ luật R01 và RR01–RR04."""

    SUPPORTED_EXTENSIONS = set(constants.RASTER_EXTENSIONS)

    def __init__(
        self,
        file_path: str,
        nodata_warning_threshold: float = 90.0,
        max_aspect_ratio: float = 2.0,
    ):
        self.file_path = file_path
        self.nodata_warning_threshold = nodata_warning_threshold
        self.max_aspect_ratio = max_aspect_ratio

    def _build_error_result(self, rule_id: str, status: str, message: str) -> dict:
        """Tạo kết quả lỗi chuẩn 7 khóa khối quality khi không thể đọc tệp Raster."""
        safe_path = self.file_path.replace("\\", "/") if isinstance(self.file_path, str) else ""
        return {
            "file_path": safe_path,
            "status": "FAIL",
            "nodata_ratio": None,
            "quality": quality_block(
                missing_crs=True,
                missing_georeference=True,
                checks=[{"rule_id": rule_id, "status": status, "message": message}],
            ),
        }

    def check(self) -> dict:
        """Chạy kiểm tra chất lượng an toàn, không crash khi gặp tệp lỗi hoặc không tồn tại."""
        # 1. Kiểm tra tệp tồn tại (B01)
        if (
            not self.file_path
            or not isinstance(self.file_path, str)
            or not os.path.isfile(self.file_path)
        ):
            return self._build_error_result(
                "B01", "ERROR", f"Không tìm thấy tệp raster: {self.file_path}"
            )

        # 2. Kiểm tra định dạng hỗ trợ (B02)
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            return self._build_error_result(
                "B02",
                "UNSUPPORTED",
                f"Định dạng '{ext}' không thuộc nhóm Raster hỗ trợ (.tif, .tiff).",
            )

        # 3. Mở và kiểm tra tệp bằng GDAL trong try-except-finally
        ds = None
        try:
            ds = gdal.Open(self.file_path, gdal.GA_ReadOnly)
            if ds is None:
                return self._build_error_result(
                    "B01", "ERROR", "GDAL không thể mở tệp (tệp có thể bị hỏng)."
                )

            return self._evaluate_dataset(ds)

        except Exception as e:
            return self._build_error_result(
                "B01", "ERROR", f"Lỗi không mong muốn khi kiểm tra chất lượng Raster: {e}"
            )
        finally:
            ds = None  # Luôn giải phóng tài nguyên tệp

    def _check_spatial(self, ds, checks):
        """R01/RR01 độc lập nhau; RR02 chỉ áp dụng khi có affine."""
        try:
            srs = ds.GetSpatialRef()
        except Exception:
            srs = None
        if srs is None:
            checks.append(
                {
                    "rule_id": "R01",
                    "status": "WARNING",
                    "message": "Tệp Raster không khai báo hệ tọa độ (CRS).",
                }
            )
        gt = ds.GetGeoTransform(can_return_null=True)
        if gt is None:
            checks.append(
                {
                    "rule_id": "RR01",
                    "status": "ERROR",
                    "message": "Tệp Raster thiếu tham chiếu địa lý affine (GeoTransform).",
                }
            )
        else:
            self._check_resolution(gt, checks)
        return srs is None, gt is None

    def _evaluate_dataset(self, ds) -> dict:
        """Điều phối luật không gian và band 1 khi datasource còn mở."""
        width, height, band_count = ds.RasterXSize, ds.RasterYSize, ds.RasterCount
        checks = []
        missing_crs, missing_georeference = self._check_spatial(ds, checks)
        nodata_ratio = 0.0
        if width <= 0 or height <= 0 or band_count <= 0:
            checks.append(
                {
                    "rule_id": "RR04",
                    "status": "WARNING",
                    "message": f"Kích thước ảnh hoặc số band bất thường ({width}x{height}, bands={band_count}).",
                }
            )
        else:
            band = ds.GetRasterBand(1)
            if band is None:
                return self._build_error_result(
                    "B01", "ERROR", "Không thể truy cập Band 1 của tệp Raster."
                )
            nodata_val = band.GetNoDataValue()
            arr = band.ReadAsArray()
            if arr is None or arr.size == 0:
                return self._build_error_result(
                    "B01", "ERROR", "Không thể đọc dữ liệu pixel từ Band 1."
                )
            nodata_ratio = self._check_pixels(arr, nodata_val, checks)
        has_failure = any(c["status"] in ("WARNING", "ERROR") for c in checks)
        return {
            "file_path": self.file_path.replace("\\", "/"),
            "status": "FAIL" if has_failure else "PASS",
            "nodata_ratio": nodata_ratio,
            "quality": quality_block(
                missing_crs=missing_crs, missing_georeference=missing_georeference, checks=checks
            ),
        }

    def _check_resolution(self, gt, checks) -> None:
        """RR02 theo độ dài hai vector pixel affine."""
        res_x, res_y = pixel_size(gt)
        if res_x <= 0 or res_y <= 0:
            checks.append(
                {
                    "rule_id": "RR02",
                    "status": "WARNING",
                    "message": f"Độ phân giải pixel không hợp lệ: X={res_x}, Y={res_y}.",
                }
            )
        else:
            aspect_ratio = max(res_x, res_y) / min(res_x, res_y)
            if aspect_ratio > self.max_aspect_ratio:
                checks.append(
                    {
                        "rule_id": "RR02",
                        "status": "WARNING",
                        "message": f"Tỷ lệ độ phân giải X/Y bất thường ({round(res_x, 4)} vs {round(res_y, 4)}).",
                    }
                )

    def _check_pixels(self, arr, nodata_val, checks) -> float:
        """RR03/RR04 trên band đã đọc; giữ tỷ lệ thực khi so ngưỡng."""
        total_pixels = arr.size
        nodata_mask = np.zeros(arr.shape, dtype=bool)
        if nodata_val is not None:
            if np.isnan(nodata_val):
                nodata_mask |= np.isnan(arr)
            else:
                nodata_mask |= arr == nodata_val
        if np.issubdtype(arr.dtype, np.floating):
            nodata_mask |= np.isnan(arr)

        nodata_count = int(np.count_nonzero(nodata_mask))
        raw_ratio = (nodata_count / total_pixels) * 100.0
        nodata_ratio = round(raw_ratio, 2)

        # Chỉ làm tròn đầu ra; phân loại theo số pixel và tỷ lệ thực.
        if nodata_count == total_pixels:
            checks.append(
                {
                    "rule_id": "RR03",
                    "status": "ERROR",
                    "message": "Toàn bộ 100% pixel của ảnh là NoData/NaN (ảnh rỗng).",
                }
            )
        elif raw_ratio >= self.nodata_warning_threshold:
            checks.append(
                {
                    "rule_id": "RR03",
                    "status": "WARNING",
                    "message": f"Tỷ lệ pixel NoData quá cao ({raw_ratio:.6g}% >= {self.nodata_warning_threshold}%).",
                }
            )
        elif nodata_count > 0:
            checks.append(
                {
                    "rule_id": "RR03",
                    "status": "INFO",
                    "message": f"Ảnh có {raw_ratio:.6g}% pixel NoData/NaN (trong ngưỡng bình thường).",
                }
            )

        # RR04 - Ảnh phẳng bất thường (min == max trên các pixel hợp lệ)
        valid_pixels = arr[~nodata_mask]
        if valid_pixels.size > 0:
            min_val = float(np.min(valid_pixels))
            max_val = float(np.max(valid_pixels))
            if min_val == max_val:
                checks.append(
                    {
                        "rule_id": "RR04",
                        "status": "WARNING",
                        "message": f"Dữ liệu ảnh phẳng bất thường: toàn bộ pixel hợp lệ đều bằng {min_val}.",
                    }
                )

        return nodata_ratio

    def apply_to_record(self, record: dict) -> dict:
        """Gắn khối quality vào bản ghi metadata sinh ra từ RasterMetadataExtractor."""
        if not isinstance(record, dict):
            return record
        qa_result = self.check()
        record["quality"] = qa_result["quality"]
        return record

    def save_to_json(self, output_path: str) -> dict:
        """Xuất báo cáo QA Raster ra tệp JSON an toàn."""
        if not output_path or os.path.isdir(output_path):
            raise IsADirectoryError(
                f"Đường dẫn đầu ra phải là tên tệp JSON, không phải thư mục: {output_path}"
            )
        data = self.check()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        return data


if __name__ == "__main__":
    exception_cases = [
        ("tests/qa_raster_data/clean_dem.tif", "Tệp sạch (PASS)"),
        ("tests/qa_raster_data/khong_ton_tai.tif", "Không tồn tại (B01)"),
        ("tests/test_data/test_1.gpkg", "Sai định dạng Vector (B02)"),
        ("tests/test_data/corrupt.tif", "Tệp .tif hỏng (B01)"),
    ]
    print("=== KIỂM THỬ XỬ LÝ NGOẠI LỆ RASTER QA (NGÀY 4 TUẦN 7) ===")
    for path, label in exception_cases:
        res = RasterQualityChecker(path).check()
        rules = [f"{c['rule_id']} ({c['status']})" for c in res["quality"]["checks"]]
        print(f"[{label:26}] Status: {res['status']:4} | Checks: {rules}")
