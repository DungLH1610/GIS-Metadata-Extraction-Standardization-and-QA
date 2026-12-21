import json
import os

from osgeo import ogr, osr

ogr.UseExceptions()

OUT_DIR = "tests/qa_vector_data"


def get_utm48n():
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32648)
    return srs


def create_gpkg(
    filename: str, layer_name: str, geom_type, srs, fields: list[tuple], features: list[tuple]
):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    if os.path.exists(path):
        os.remove(path)
    driver = ogr.GetDriverByName("GPKG")
    ds = driver.CreateDataSource(path)
    layer = ds.CreateLayer(layer_name, srs=srs, geom_type=geom_type)

    for fname, ftype in fields:
        layer.CreateField(ogr.FieldDefn(fname, ftype))

    defn = layer.GetLayerDefn()
    for wkt, attrs in features:
        feat = ogr.Feature(defn)
        for k, v in attrs.items():
            if v is not None:
                feat.SetField(k, v)
        if wkt is not None:
            feat.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
        layer.CreateFeature(feat)
        feat = None
    ds = None


# 6. RV03 - Mixed Geometry (GeoJSON chứa lẫn Point và Polygon trong cùng 1 lớp)
mixed_geojson = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {"id": 1},
            "geometry": {"type": "Point", "coordinates": [107.1, 21.0]},
        },
        {
            "type": "Feature",
            "properties": {"id": 2},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[107.0, 21.0], [107.2, 21.0], [107.2, 21.2], [107.0, 21.0]]],
            },
        },
    ],
}


def main() -> None:
    """Sinh bộ fixture khi gọi trực tiếp; import chỉ khai báo dữ liệu/hàm."""
    os.makedirs(OUT_DIR, exist_ok=True)
    # 1. R01 - Thiếu CRS (srs=None)
    create_gpkg(
        "missing_crs.gpkg",
        "pit_no_crs",
        ogr.wkbPolygon,
        srs=None,
        fields=[("pit_id", ogr.OFTString)],
        features=[("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))", {"pit_id": "P01"})],
    )
    # 2. RV01 - 1 đối tượng có hình học rỗng (None) trong tổng số 2 đối tượng
    create_gpkg(
        "empty_geometry.gpkg",
        "blast_holes",
        ogr.wkbPoint,
        srs=get_utm48n(),
        fields=[("hole_id", ogr.OFTString)],
        features=[
            ("POINT (722000 2321000)", {"hole_id": "BH01"}),
            (None, {"hole_id": "BH02"}),
        ],
    )
    # 3. RV02 - 1 Polygon tự cắt hình nơ (bow-tie -> Invalid theo OGC)
    create_gpkg(
        "invalid_polygon.gpkg",
        "stockpiles",
        ogr.wkbPolygon,
        srs=get_utm48n(),
        fields=[("pile_id", ogr.OFTString)],
        features=[
            ("POLYGON ((0 0, 10 10, 10 0, 0 10, 0 0))", {"pile_id": "SP01"}),
        ],
    )
    # 4. RV04 - 2 giá trị NULL ở các trường bắt buộc (road_id, status)
    create_gpkg(
        "null_attributes.gpkg",
        "haul_roads",
        ogr.wkbLineString,
        srs=get_utm48n(),
        fields=[("road_id", ogr.OFTString), ("status", ogr.OFTString)],
        features=[
            ("LINESTRING (0 0, 10 10)", {"road_id": "R01", "status": "ACTIVE"}),
            ("LINESTRING (10 10, 20 20)", {"road_id": None, "status": "ACTIVE"}),
            ("LINESTRING (20 20, 30 30)", {"road_id": "R03", "status": None}),
        ],
    )
    # 5. RV05 - Trùng lặp khóa ID nghiệp vụ (hole_id = "BH01" xuất hiện 2 lần -> 1 bản ghi trùng)
    create_gpkg(
        "duplicate_id.gpkg",
        "blast_holes",
        ogr.wkbPoint,
        srs=get_utm48n(),
        fields=[("hole_id", ogr.OFTString)],
        features=[
            ("POINT (722000 2321000)", {"hole_id": "BH01"}),
            ("POINT (722010 2321010)", {"hole_id": "BH01"}),
            ("POINT (722020 2321020)", {"hole_id": "BH02"}),
        ],
    )
    with open(os.path.join(OUT_DIR, "mixed_geometry.geojson"), "w", encoding="utf-8") as f:
        json.dump(mixed_geojson, f, indent=2)
    print(f"Đã tạo thành công 6 tệp Test Case lỗi Vector tại: {OUT_DIR}")


if __name__ == "__main__":
    main()
