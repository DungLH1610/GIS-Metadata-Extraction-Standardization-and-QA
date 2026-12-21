import os

import numpy as np
from osgeo import gdal, osr

gdal.UseExceptions()

OUT_DIR = "tests/qa_raster_data"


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
) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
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


# Giữ các biến mẫu ở phạm vi module để caller cũ tiếp tục truy cập.
utm_wkt = get_utm48n_wkt()
normal_gt = (722000.0, 10.0, 0.0, 2322000.0, 0.0, -10.0)
gradient_data = np.linspace(100.0, 300.0, 400, dtype=np.float32).reshape((20, 20))


# 2. Ca PASS có NoData vùng viền bình thường (25% NoData -> chỉ ghi INFO, không FAIL)
partial_nodata = gradient_data.copy()
partial_nodata[:5, :] = -9999.0


# 5. RR02 - Độ phân giải bất thường (X=1.0m, Y=50.0m -> lệch tỷ lệ 50 lần)
abnormal_gt = (722000.0, 1.0, 0.0, 2322000.0, 0.0, -50.0)

# 6. RR03 - Toàn bộ ảnh là NoData (100% pixel trống)
all_nodata = np.full((20, 20), -9999.0, dtype=np.float32)

# 7. RR04 - Ảnh phẳng bất thường (min == max == 150.0)
constant_data = np.full((20, 20), 150.0, dtype=np.float32)


def main() -> None:
    """Sinh bộ fixture khi gọi trực tiếp; import chỉ khai báo dữ liệu/hàm."""
    os.makedirs(OUT_DIR, exist_ok=True)
    # 1. Ca PASS sạch hoàn toàn (0% NoData, đủ CRS, Georeference, độ phân giải đều 10x10m)
    create_geotiff("clean_dem.tif", gradient_data, geotransform=normal_gt, projection_wkt=utm_wkt)
    create_geotiff(
        "raster_partial_nodata.tif",
        partial_nodata,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
        nodata=-9999.0,
    )
    # 3. R01 - Thiếu CRS (có GeoTransform nhưng không có Projection)
    create_geotiff("raster_no_crs.tif", gradient_data, geotransform=normal_gt, projection_wkt=None)
    # 4. RR01 (+ R01) - Thiếu cả Georeference lẫn CRS
    create_geotiff("raster_no_georef.tif", gradient_data, geotransform=None, projection_wkt=None)
    create_geotiff(
        "raster_abnormal_res.tif", gradient_data, geotransform=abnormal_gt, projection_wkt=utm_wkt
    )
    create_geotiff(
        "raster_all_nodata.tif",
        all_nodata,
        geotransform=normal_gt,
        projection_wkt=utm_wkt,
        nodata=-9999.0,
    )
    create_geotiff(
        "raster_constant.tif", constant_data, geotransform=normal_gt, projection_wkt=utm_wkt
    )
    print(f"Đã tạo thành công 7 tệp Test Case Raster tại: {OUT_DIR}")


if __name__ == "__main__":
    main()
