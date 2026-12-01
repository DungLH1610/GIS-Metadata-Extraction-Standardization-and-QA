import os
from osgeo import gdal

# Bật chế độ báo lỗi rõ ràng của GDAL
gdal.UseExceptions()

# Đường dẫn tệp test (đổi lần lượt giữa dem_khu_mo.tif và mo_ha_tu.tiff)
file_path = "tests/test_data/mo_ha_tu.tiff"

ds = gdal.Open(file_path, gdal.GA_ReadOnly)

# 1. Thông tin nhận diện cơ bản
driver_name = ds.GetDriver().ShortName
file_size_kb = round(os.path.getsize(file_path) / 1024, 2)
width = ds.RasterXSize
height = ds.RasterYSize
band_count = ds.RasterCount

# 2. Hệ tọa độ (CRS) - nếu thiếu thì để None, không tự suy đoán
srs = ds.GetSpatialRef()
if srs:
    crs_name = srs.GetName()
    auth_name = srs.GetAuthorityName(None)
    auth_code = srs.GetAuthorityCode(None)
    epsg_code = f"{auth_name}:{auth_code}" if auth_name and auth_code else None
    is_projected = srs.IsProjected() == 1
    units = srs.GetLinearUnitsName() if is_projected else srs.GetAngularUnitsName()
else:
    crs_name = epsg_code = units = None
    is_projected = False

# 3. GeoTransform -> Độ phân giải [res_x, res_y] dương & Bounding Box (Extent)
gt = ds.GetGeoTransform()
pixel_resolution = [round(abs(gt[1]), 4), round(abs(gt[5]), 4)]

# Tính extent vẫn dùng gt[5] gốc (có dấu âm) để không bị ngược ymin/ymax
x1 = gt[0]
y1 = gt[3]
x2 = gt[0] + width * gt[1]
y2 = gt[3] + height * gt[5]
xmin, xmax = round(min(x1, x2), 4), round(max(x1, x2), 4)
ymin, ymax = round(min(y1, y2), 4), round(max(y1, y2), 4)

# 4. Thông tin Band 1 (kiểu pixel, NoData, min/max)
band = ds.GetRasterBand(1)
data_type = gdal.GetDataTypeName(band.DataType)
nodata_value = band.GetNoDataValue()

# ComputeRasterMinMax(False): tính chính xác (exact) trên toàn bộ pixel, tự bỏ qua NoData/NaN
min_val, max_val = band.ComputeRasterMinMax(False)
min_value = round(float(min_val), 4)
max_value = round(float(max_val), 4)

# In kết quả ra màn hình console để đối chiếu Ground Truth
print(f"=== FILE: {file_path} ===")
print(f"  Format / Size : {driver_name} | {file_size_kb} KB")
print(f"  Dimensions    : {width} x {height} | Bands: {band_count} | DataType: {data_type}")
print(f"  CRS           : {crs_name} | EPSG: {epsg_code} | Projected: {is_projected} | Units: {units}")
print(f"  Resolution    : {pixel_resolution}")
print(f"  Extent        : xmin={xmin}, ymin={ymin}, xmax={xmax}, ymax={ymax}")
print(f"  NoData        : {nodata_value}")
print(f"  Min / Max     : min={min_value}, max={max_value}")

ds = None  # Đóng tệp sau khi đọc xong