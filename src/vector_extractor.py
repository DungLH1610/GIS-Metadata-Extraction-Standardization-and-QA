import os
from osgeo import ogr

# Bật chế độ báo lỗi rõ ràng của GDAL/OGR
ogr.UseExceptions()

# Đường dẫn tệp test (sử dụng test_1.gpkg đã được chuẩn hóa 6 lớp dữ liệu)
file_path = "tests/test_data/test_1.gpkg"

if not os.path.exists(file_path):
    # Fallback kiểm tra trong tuan_2 nếu chưa copy vào tests
    fallback_path = os.path.join("tuan_2", "test_1.gpkg")
    if os.path.exists(fallback_path):
        file_path = fallback_path
    else:
        raise FileNotFoundError(f"Không tìm thấy tệp vector tại: {file_path}")

ds = ogr.Open(file_path)
driver_name = ds.GetDriver().GetName()
file_size_kb = round(os.path.getsize(file_path) / 1024, 2)

print(f"=== FILE: {file_path} | Format: {driver_name} | Size: {file_size_kb} KB ===")
print(f"Tổng số layer: {ds.GetLayerCount()}\n")

# Duyệt qua từng layer (hỗ trợ GeoPackage có nhiều lớp)
for i in range(ds.GetLayerCount()):
    layer = ds.GetLayerByIndex(i)
    layer_name = layer.GetName()
    feature_count = layer.GetFeatureCount()

    # 1. Loại hình học & kiểm tra tọa độ Z
    geom_type_code = layer.GetGeomType()
    geom_type_name = ogr.GeometryTypeToName(geom_type_code)
    has_z = ogr.GT_HasZ(geom_type_code) == 1

    # 2. Hệ tọa độ (CRS) - nếu không có thì để None, không tự suy đoán
    srs = layer.GetSpatialRef()
    if srs:
        crs_name = srs.GetName()
        epsg_code = f"{srs.GetAuthorityName(None)}:{srs.GetAuthorityCode(None)}" if srs.GetAuthorityCode(None) else None
        is_projected = srs.IsProjected() == 1
        units = srs.GetLinearUnitsName() if is_projected else srs.GetAngularUnitsName()
    else:
        crs_name = epsg_code = units = None
        is_projected = False

    # 3. Phạm vi không gian (Extent: xmin, xmax, ymin, ymax trong OGR)
    xmin, xmax, ymin, ymax = layer.GetExtent()

    # 4. Danh sách trường thuộc tính (Schema)
    layer_defn = layer.GetLayerDefn()
    fields = []
    for f_idx in range(layer_defn.GetFieldCount()):
        field_defn = layer_defn.GetFieldDefn(f_idx)
        fields.append({
            "name": field_defn.GetName(),
            "type": field_defn.GetTypeName()
        })

    # In kết quả ra màn hình console để kiểm tra
    print(f"--- Layer {i + 1}: {layer_name} ---")
    print(f"  Geometry    : {geom_type_name} (has_z={has_z})")
    print(f"  CRS         : {crs_name} | EPSG: {epsg_code} | Projected: {is_projected} | Units: {units}")
    print(f"  Extent      : xmin={xmin}, ymin={ymin}, xmax={xmax}, ymax={ymax}")
    print(f"  Features    : {feature_count}")
    print(f"  Fields      : {fields}\n")

ds = None  # Đóng tệp sau khi đọc xong