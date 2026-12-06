import os
import numpy as np
from osgeo import gdal

gdal.UseExceptions()


def check_raster_quality(
    file_path: str,
    nodata_warning_threshold: float = 90.0,
    max_aspect_ratio: float = 2.0,
) -> dict:
    """Kiểm tra chất lượng (R01, RR01-RR04) cho một tệp Raster (GeoTIFF)."""
    ds = gdal.Open(file_path, gdal.GA_ReadOnly)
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
        # 3. RR02 - Độ phân giải pixel bất thường (chỉ kiểm tra khi có Georeference)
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
            if aspect_ratio > max_aspect_ratio:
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

        # Xác định mặt nạ pixel trống (gồm cả NoData khai báo và NaN nếu là mảng float)
        nodata_mask = np.zeros(arr.shape, dtype=bool)
        if nodata_val is not None:
            if np.isnan(nodata_val):
                nodata_mask |= np.isnan(arr)
            else:
                nodata_mask |= arr == nodata_val
        if np.issubdtype(arr.dtype, np.floating):
            nodata_mask |= np.isnan(arr)

        nodata_count = int(np.count_nonzero(nodata_mask))
        nodata_ratio = round((nodata_count / total_pixels) * 100.0, 2) if total_pixels > 0 else 100.0

        # RR03 - Phân loại tỷ lệ NoData (100% -> ERROR, >=90% -> WARNING, >0% -> INFO)
        if nodata_ratio >= 100.0:
            checks.append(
                {
                    "rule_id": "RR03",
                    "status": "ERROR",
                    "message": "Toàn bộ 100% pixel của ảnh là NoData/NaN (ảnh rỗng).",
                }
            )
        elif nodata_ratio >= nodata_warning_threshold:
            checks.append(
                {
                    "rule_id": "RR03",
                    "status": "WARNING",
                    "message": f"Tỷ lệ pixel NoData quá cao ({nodata_ratio}% >= {nodata_warning_threshold}%).",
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

    ds = None  # Đóng tệp sau khi đọc xong

    # Chỉ tính FAIL khi có WARNING hoặc ERROR (INFO vẫn là PASS)
    has_failure = any(c["status"] in ("WARNING", "ERROR") for c in checks)
    return {
        "file_path": file_path.replace("\\", "/"),
        "status": "FAIL" if has_failure else "PASS",
        "missing_crs": missing_crs,
        "missing_georeference": missing_georeference,
        "nodata_ratio": nodata_ratio,
        "checks": checks,
    }


if __name__ == "__main__":
    test_cases = [
        ("tests/qa_raster_data/clean_dem.tif", "PASS"),
        ("tests/qa_raster_data/raster_partial_nodata.tif", "PASS/INFO"),
        ("tests/qa_raster_data/raster_no_crs.tif", "R01"),
        ("tests/qa_raster_data/raster_no_georef.tif", "R01+RR01"),
        ("tests/qa_raster_data/raster_abnormal_res.tif", "RR02"),
        ("tests/qa_raster_data/raster_all_nodata.tif", "RR03"),
        ("tests/qa_raster_data/raster_constant.tif", "RR04"),
    ]

    print("=== KẾT QUẢ CHẠY CODE LÕI RASTER QA (NGÀY 2 TUẦN 7) ===")
    for path, expected_tag in test_cases:
        res = check_raster_quality(path)
        rules = [f"{c['rule_id']}({c['status']})" for c in res["checks"]]
        print(
            f"[{expected_tag:9}] {os.path.basename(path):27} | "
            f"Status: {res['status']:4} | NoData: {res['nodata_ratio']:6.2f}% | Checks: {rules}"
        )