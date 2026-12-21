import json
import os
import shutil

from osgeo import ogr, osr

ogr.UseExceptions()

OUT_DIR = "data/03_error_cases/vector_errors"
CLEAN_SOURCE_GPKG = "tests/test_data/test_1.gpkg"


def get_utm48n() -> osr.SpatialReference:
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32648)
    return srs


def create_vector_file(
    driver_name: str,
    filename: str,
    layer_name: str,
    geom_type,
    srs,
    fields: list[tuple],
    features: list[tuple],
) -> str:
    """Tạo tệp Vector (.gpkg hoặc .shp) với danh sách thuộc tính và hình học chỉ định."""
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    driver = ogr.GetDriverByName(driver_name)
    if os.path.exists(path):
        driver.DeleteDataSource(path)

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
    return path


def build_all_vector_error_cases() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    utm48n = get_utm48n()

    # EC01: Bản sao sạch đối chứng từ test_1.gpkg (PASS)
    ec01_path = os.path.join(OUT_DIR, "v_clean_baseline.gpkg")
    if os.path.isfile(CLEAN_SOURCE_GPKG):
        shutil.copy2(CLEAN_SOURCE_GPKG, ec01_path)
    else:
        raise FileNotFoundError(f"Không tìm thấy tệp đối chứng sạch tại {CLEAN_SOURCE_GPKG}")

    # EC02: Thiếu khai báo CRS (R01 - WARNING)
    create_vector_file(
        "GPKG",
        "v_missing_crs.gpkg",
        "mine_boundary",
        ogr.wkbPolygon,
        srs=None,
        fields=[("pit_id", ogr.OFTString)],
        features=[
            (
                "POLYGON ((722000 2321000, 723000 2321000, 723000 2322000, 722000 2322000, 722000 2321000))",
                {"pit_id": "M01"},
            )
        ],
    )

    # EC03: 2 đối tượng hình học rỗng trong tổng số 4 đối tượng (RV01 - ERROR, count=2)
    create_vector_file(
        "GPKG",
        "v_empty_geom.gpkg",
        "blast_holes",
        ogr.wkbPoint,
        srs=utm48n,
        fields=[("hole_id", ogr.OFTString)],
        features=[
            ("POINT (722100 2321100)", {"hole_id": "BH01"}),
            (None, {"hole_id": "BH02"}),
            ("POINT (722200 2321200)", {"hole_id": "BH03"}),
            (None, {"hole_id": "BH04"}),
        ],
    )

    # EC04: 2 đa giác tự cắt hình nơ trong tổng số 3 đối tượng (RV02 - ERROR, count=2)
    create_vector_file(
        "GPKG",
        "v_invalid_polygon.gpkg",
        "stockpiles",
        ogr.wkbPolygon,
        srs=utm48n,
        fields=[("pile_id", ogr.OFTString)],
        features=[
            ("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))", {"pile_id": "SP01"}),
            ("POLYGON ((0 0, 10 10, 10 0, 0 10, 0 0))", {"pile_id": "SP02"}),
            ("POLYGON ((20 20, 30 30, 30 20, 20 30, 20 20))", {"pile_id": "SP03"}),
        ],
    )

    # EC05: Trộn lẫn Point, LineString và Polygon trong cùng GeoJSON (RV03 - WARNING)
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
                    "type": "LineString",
                    "coordinates": [[107.1, 21.0], [107.15, 21.05]],
                },
            },
            {
                "type": "Feature",
                "properties": {"id": 3},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[107.0, 21.0], [107.2, 21.0], [107.2, 21.2], [107.0, 21.0]]],
                },
            },
        ],
    }
    with open(os.path.join(OUT_DIR, "v_mixed_geom.geojson"), "w", encoding="utf-8") as f:
        json.dump(mixed_geojson, f, indent=2)

    # EC06: 3 giá trị NULL/rỗng ở các trường bắt buộc road_id, status (RV04 - ERROR, count=3)
    create_vector_file(
        "GPKG",
        "v_null_required.gpkg",
        "haul_roads",
        ogr.wkbLineString,
        srs=utm48n,
        fields=[("road_id", ogr.OFTString), ("status", ogr.OFTString)],
        features=[
            ("LINESTRING (0 0, 10 10)", {"road_id": "R01", "status": "ACTIVE"}),
            ("LINESTRING (10 10, 20 20)", {"road_id": None, "status": "ACTIVE"}),
            ("LINESTRING (20 20, 30 30)", {"road_id": "R03", "status": None}),
            ("LINESTRING (30 30, 40 40)", {"road_id": "", "status": "CLOSED"}),
        ],
    )

    # EC07: 2 bản ghi trùng lặp khóa hole_id (RV05 - ERROR, count=2)
    create_vector_file(
        "GPKG",
        "v_duplicate_id.gpkg",
        "blast_holes",
        ogr.wkbPoint,
        srs=utm48n,
        fields=[("hole_id", ogr.OFTString)],
        features=[
            ("POINT (722000 2321000)", {"hole_id": "BH01"}),
            ("POINT (722010 2321010)", {"hole_id": "BH01"}),  # Trùng lần 1
            ("POINT (722020 2321020)", {"hole_id": "BH02"}),
            ("POINT (722030 2321030)", {"hole_id": "BH02"}),  # Trùng lần 2
            ("POINT (722040 2321040)", {"hole_id": "BH03"}),
        ],
    )

    # EC08: Shapefile đủ .shx/.dbf nhưng cố tình xóa .prj (RV06 + R01 - WARNING)
    shp_no_prj = create_vector_file(
        "ESRI Shapefile",
        "v_shp_missing_prj.shp",
        "v_shp_missing_prj",
        ogr.wkbPolygon,
        srs=utm48n,
        fields=[("pit_id", ogr.OFTString)],
        features=[("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))", {"pit_id": "P01"})],
    )
    prj_file = os.path.splitext(shp_no_prj)[0] + ".prj"
    if os.path.exists(prj_file):
        os.remove(prj_file)

    # EC09: Shapefile cố tình xóa tệp bắt buộc .dbf (RV06 - ERROR)
    shp_no_dbf = create_vector_file(
        "ESRI Shapefile",
        "v_shp_missing_dbf.shp",
        "v_shp_missing_dbf",
        ogr.wkbPolygon,
        srs=utm48n,
        fields=[("pit_id", ogr.OFTString)],
        features=[("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))", {"pit_id": "P02"})],
    )
    dbf_file = os.path.splitext(shp_no_dbf)[0] + ".dbf"
    if os.path.exists(dbf_file):
        os.remove(dbf_file)

    # EC10: Lỗi tổ hợp (Thiếu CRS + 1 hình học rỗng + 1 đa giác tự cắt -> R01, RV01, RV02)
    create_vector_file(
        "GPKG",
        "v_multi_errors.gpkg",
        "benches",
        ogr.wkbPolygon,
        srs=None,
        fields=[("bench_id", ogr.OFTString)],
        features=[
            ("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))", {"bench_id": "B01"}),
            (None, {"bench_id": "B02"}),
            ("POLYGON ((0 0, 10 10, 10 0, 0 10, 0 0))", {"bench_id": "B03"}),
        ],
    )

    print(f"Đã tạo thành công 10 ca kiểm thử Vector (EC01–EC10) tại: {OUT_DIR}")


if __name__ == "__main__":
    build_all_vector_error_cases()
