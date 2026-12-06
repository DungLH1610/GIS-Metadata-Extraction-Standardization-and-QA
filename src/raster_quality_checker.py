import json
import os
import numpy as np
from osgeo import gdal

gdal.UseExceptions()


class RasterQualityChecker:
    """Kiểm tra chất lượng dữ liệu Raster (GeoTIFF) theo bộ luật R01 và RR01–RR04."""

    def __init__(
        self,
        file_path: str,
        nodata_warning_threshold: float = 90.0,
        max_aspect_ratio: float = 2.0,
    ):
        self.file_path = file_path
        self.nodata_warning_threshold = nodata_warning_threshold
        self.max_aspect_ratio = max_aspect_ratio

    def check(self) -> dict:
        """Chạy kiểm tra chất lượng và trả về kết quả kèm khối quality chuẩn 7 khóa."""
        ds = gdal.Open(self.file_path, gdal.GA_ReadOnly)
        width = ds.RasterXSize
        height = ds.RasterYSize
        band_count = ds.RasterCount
        checks = []

        # 1. R01 - Thiếu hệ tọa độ (Missing CRS)
        srs = ds.GetSpatialRef()
        missing_crs = srs is None
        if missing_crs:
            checks.append(
                {
                    "rule_id": "R01",
                    "status": "WARNING",
                    "message": "Tệp Raster không khai báo hệ tọa độ (CRS).",
                }
            )

        # 2. RR01 - Thiếu tham chiếu địa lý (Missing Georeference)
        gt = ds.GetGeoTransform()
        missing_georeference = (gt == (0.0, 1.0, 0.0, 0.0, 0.0, 1.0)) and (srs is None)
        if missing_georeference:
            checks.append(
                {
                    "rule_id": "RR01",
                    "status": "ERROR",
                    "message": "Tệp Raster thiếu tham chiếu địa lý (GeoTransform mặc định và không có CRS).",
                }
            )
        else:
            # 3. RR02 - Độ phân giải pixel bất thường
            res_x = abs(gt[1])
            res_y = abs(gt[5])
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

        # 4. Kiểm tra kích thước / số band & đọc Band 1 cho RR03, RR04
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
            nodata_val = band.GetNoDataValue()
            arr = band.ReadAsArray()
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
            nodata_ratio = (
                round((nodata_count / total_pixels) * 100.0, 2)
                if total_pixels > 0
                else 100.0
            )

            # RR03 - Tỷ lệ NoData/NaN
            if nodata_ratio >= 100.0:
                checks.append(
                    {
                        "rule_id": "RR03",
                        "status": "ERROR",
                        "message": "Toàn bộ 100% pixel của ảnh là NoData/NaN (ảnh rỗng).",
                    }
                )
            elif nodata_ratio >= self.nodata_warning_threshold:
                checks.append(
                    {
                        "rule_id": "RR03",
                        "status": "WARNING",
                        "message": f"Tỷ lệ pixel NoData quá cao ({nodata_ratio}% >= {self.nodata_warning_threshold}%).",
                    }
                )
            elif nodata_ratio > 0.0:
                checks.append(
                    {
                        "rule_id": "RR03",
                        "status": "INFO",
                        "message": f"Ảnh có {nodata_ratio}% pixel NoData/NaN (trong ngưỡng bình thường).",
                    }
                )

            # RR04 - Ảnh phẳng bất thường (min == max)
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

        ds = None

        has_failure = any(c["status"] in ("WARNING", "ERROR") for c in checks)
        quality_block = {
            "missing_crs": missing_crs,
            "empty_geometry_count": 0,
            "invalid_geometry_count": 0,
            "null_attributes_count": 0,
            "duplicate_id_count": 0,
            "missing_georeference": missing_georeference,
            "checks": checks,
        }

        return {
            "file_path": self.file_path.replace("\\", "/"),
            "status": "FAIL" if has_failure else "PASS",
            "nodata_ratio": nodata_ratio,
            "quality": quality_block,
        }

    def apply_to_record(self, record: dict) -> dict:
        """Gắn khối quality vào bản ghi metadata sinh ra từ RasterMetadataExtractor."""
        qa_result = self.check()
        record["quality"] = qa_result["quality"]
        return record

    def save_to_json(self, output_path: str) -> dict:
        """Xuất báo cáo QA Raster ra tệp JSON."""
        data = self.check()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        return data


if __name__ == "__main__":
    sample_out = "tests/output/raster_qa_sample.json"
    checker = RasterQualityChecker("tests/qa_raster_data/raster_all_nodata.tif")
    res = checker.save_to_json(sample_out)
    print(f"Đã xuất báo cáo QA Raster chuẩn JSON ra: {sample_out}")
    print(f"Status: {res['status']} | NoData: {res['nodata_ratio']}%")