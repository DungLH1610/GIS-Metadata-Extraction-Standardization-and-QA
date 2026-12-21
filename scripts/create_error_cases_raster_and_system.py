import os
import numpy as np
from osgeo import gdal, osr

gdal.UseExceptions()

RASTER_DIR = "data/03_error_cases/raster_errors"
SYSTEM_DIR = "data/03_error_cases/system_errors"


def get_utm48n_wkt() -> str:
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32648)
    return srs.ExportToWkt()


def create_geotiff(
    filename: str,
    array: np.ndarray,
    geotransform=None,
    projection_wkt: str | None = None,
    nodata: float | None = -9999.0,
) -> str:
    """Tạo tệp GeoTIFF 1-band Float32 nhỏ gọn phục vụ kiểm thử QA Raster."""
    os.makedirs(RASTER_DIR, exist_ok=True)
    path = os.path.join(RASTER_DIR, filename)
    if os.path.exists(path):
        os.remove(path)

    rows, cols = array.shape
    driver = gdal.GetDriverByName("GTiff")
    ds = driver.Create(path, cols, rows, 1, gdal.GDT_Float32)

    if geotransform is not None:
        ds.SetGeoTransform(geotransform)
    if projection_wkt is not None:
        ds.SetProjection(projection_wkt)

    band = ds.GetRasterBand(1)
    if nodata is not None:
        band.SetNoDataValue(nodata)
    band.WriteArray(array.astype(np.float32))
    band.FlushCache()
    ds = None
    return path


def build_raster_and_system_error_cases() -> None:
    os.makedirs(RASTER_DIR, exist_ok=True)
    os.makedirs(SYSTEM_DIR, exist_ok=True)
    utm_wkt = get_utm48n_wkt()
    normal_gt = (722000.0, 10.0, 0.0, 2322000.0, 0.0, -10.0)
    gradient_data = np.linspace(100.0, 300.0, 400, dtype=np.float32).reshape((20, 20))

    # --- NHÓM RASTER (EC11 - EC18) ---

    # EC11: Đối chứng GeoTIFF sạch 0% NoData (PASS)
    create_geotiff(
        "r_clean_dem.tif",
        gradient_data,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
    )

    # EC12: 25% NoData vùng viền bình thường -> chỉ ghi RR03 (INFO), vẫn PASS
    partial_nodata = gradient_data.copy()
    partial_nodata[:5, :] = -9999.0  # 5/20 hàng = 25%
    create_geotiff(
        "r_partial_nodata.tif",
        partial_nodata,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
        nodata=-9999.0,
    )

    # EC13: Có GeoTransform nhưng thiếu CRS (R01 - WARNING)
    create_geotiff(
        "r_missing_crs.tif",
        gradient_data,
        geotransform=normal_gt,
        projection_wkt=None,
    )

    # EC14: Thiếu cả CRS lẫn GeoTransform (R01 + RR01 - ERROR)
    create_geotiff(
        "r_missing_georef.tif",
        gradient_data,
        geotransform=None,
        projection_wkt=None,
    )

    # EC15: Độ phân giải lệch tỷ lệ 50 lần (X=1.0m, Y=50.0m -> RR02 - WARNING)
    abnormal_gt = (722000.0, 1.0, 0.0, 2322000.0, 0.0, -50.0)
    create_geotiff(
        "r_abnormal_res.tif",
        gradient_data,
        geotransform=abnormal_gt,
        projection_wkt=utm_wkt,
    )

    # EC16: 95% pixel là NoData (>= 90% ngưỡng cảnh báo -> RR03 - WARNING)
    # Giữ lại 1 hàng cuối (20 pixel có giá trị khác nhau) để không bị dính thêm RR04
    high_nodata = gradient_data.copy()
    high_nodata[:19, :] = -9999.0  # 19/20 hàng = 95%
    create_geotiff(
        "r_high_nodata_95.tif",
        high_nodata,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
        nodata=-9999.0,
    )

    # EC17: 100% pixel là NoData -> ảnh rỗng hoàn toàn (RR03 - ERROR)
    all_nodata = np.full((20, 20), -9999.0, dtype=np.float32)
    create_geotiff(
        "r_all_nodata_100.tif",
        all_nodata,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
        nodata=-9999.0,
    )

    # EC18: Ảnh phẳng bất thường (min == max == 120.0 -> RR04 - WARNING)
    constant_data = np.full((20, 20), 120.0, dtype=np.float32)
    create_geotiff(
        "r_constant_flat.tif",
        constant_data,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
    )

    # --- NHÓM SYSTEM / FILE-LEVEL (EC19 - EC21) ---

    # EC19: Tệp .tif hỏng cấu trúc (B01 - ERROR)
    with open(os.path.join(SYSTEM_DIR, "s_corrupt_raster.tif"), "wb") as f:
        f.write(b"CORRUPT_GEOTIFF_HEADER_DATA_NOT_READABLE")

    # EC20: Tệp .geojson cắt cụt cú pháp JSON (B01 - ERROR)
    with open(
        os.path.join(SYSTEM_DIR, "s_corrupt_geojson.geojson"), "w", encoding="utf-8"
    ) as f:
        f.write('{"type": "FeatureCollection", "features": [{"type": "Feature"')

    # EC21: Tệp văn bản không thuộc định dạng GIS hỗ trợ (B02 - UNSUPPORTED)
    with open(
        os.path.join(SYSTEM_DIR, "s_unsupported_doc.txt"), "w", encoding="utf-8"
    ) as f:
        f.write("Tep ghi chu khong phai du lieu GIS dung de kiem thu luat B02.\n")

    print(f"Đã tạo thành công 8 ca Raster (EC11–EC18) tại: {RASTER_DIR}")
    print(f"Đã tạo thành công 3 ca System (EC19–EC21) tại: {SYSTEM_DIR}")


if __name__ == "__main__":
    build_raster_and_system_error_cases()