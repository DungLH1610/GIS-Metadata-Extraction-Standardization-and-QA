import os

import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
ogr.UseExceptions()

GPKG_PATH = "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/openpit_realistic_layers.gpkg"
GEOJSON_PATH = "data/02_realistic_openpit/OpenPit_Realistic_v1/vector/blast_holes.geojson"
DEM_PATH = "data/02_realistic_openpit/OpenPit_Realistic_v1/raster/mo_ha_tu.tiff"


def get_utm48n() -> osr.SpatialReference:
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32648)
    return srs


def load_dem(dem_path: str):
    ds = gdal.Open(dem_path, gdal.GA_ReadOnly)
    gt = ds.GetGeoTransform()
    arr = ds.GetRasterBand(1).ReadAsArray()
    ds = None
    return gt, arr


def sample_elevation(x: float, y: float, gt, arr: np.ndarray) -> float:
    """Lấy cao độ thực (m) tại tọa độ (x, y) từ mảng DEM."""
    col = int((x - gt[0]) / gt[1])
    row = int((y - gt[3]) / gt[5])
    if 0 <= row < arr.shape[0] and 0 <= col < arr.shape[1]:
        val = float(arr[row, col])
        if not np.isnan(val):
            return round(val, 2)
    return 50.0


def sample_points_inside_polygon(geom, max_points: int = 5) -> list[tuple[float, float]]:
    """Sinh tối đa max_points điểm nằm hoàn toàn bên trong một Polygon."""
    minx, maxx, miny, maxy = geom.GetEnvelope()
    xs = np.linspace(minx, maxx, 8)[1:-1]
    ys = np.linspace(miny, maxy, 8)[1:-1]

    points = []
    for y in ys:
        for x in xs:
            pt = ogr.Geometry(ogr.wkbPoint)
            pt.AddPoint(float(x), float(y))
            if geom.Contains(pt):
                points.append((float(x), float(y)))
                if len(points) >= max_points:
                    return points

    # Dự phòng nếu polygon nhỏ: lấy điểm đại diện bên trong
    if not points:
        pt = geom.PointOnSurface()
        points.append((pt.GetX(), pt.GetY()))
    return points


def main() -> None:
    gt, dem_arr = load_dem(DEM_PATH)
    utm48n = get_utm48n()

    # 1. Đọc hình học các tầng benches và ranh giới moong pit_boundary từ GPKG
    gpkg_ds = ogr.Open(GPKG_PATH, 1)  # Chế độ cập nhật (1 = write)
    benches_layer = gpkg_ds.GetLayerByName("benches")
    pit_layer = gpkg_ds.GetLayerByName("pit_boundary")

    blast_candidates = []
    for idx, feat in enumerate(benches_layer, start=1):
        geom = feat.GetGeometryRef()
        if geom is None:
            continue
        bid = feat.GetField("bench_id") if feat.GetFieldIndex("bench_id") != -1 else f"B{idx:02d}"
        pts = sample_points_inside_polygon(geom, max_points=5)
        for x, y in pts:
            blast_candidates.append((bid or f"B{idx:02d}", x, y))

    survey_candidates = []
    for feat in pit_layer:
        geom = feat.GetGeometryRef()
        if geom is not None:
            survey_candidates.extend(sample_points_inside_polygon(geom, max_points=12))

    # 2. Tạo tệp blast_holes.geojson (Point 2D, 20-30 lỗ khoan)
    gj_driver = ogr.GetDriverByName("GeoJSON")
    if os.path.exists(GEOJSON_PATH):
        gj_driver.DeleteDataSource(GEOJSON_PATH)

    gj_ds = gj_driver.CreateDataSource(GEOJSON_PATH)
    bh_layer = gj_ds.CreateLayer("blast_holes", srs=utm48n, geom_type=ogr.wkbPoint)
    bh_layer.CreateField(ogr.FieldDefn("hole_id", ogr.OFTString))
    bh_layer.CreateField(ogr.FieldDefn("bench_id", ogr.OFTString))
    bh_layer.CreateField(ogr.FieldDefn("depth_m", ogr.OFTReal))
    bh_layer.CreateField(ogr.FieldDefn("diameter_mm", ogr.OFTReal))
    bh_layer.CreateField(ogr.FieldDefn("elevation", ogr.OFTReal))

    bh_defn = bh_layer.GetLayerDefn()
    for i, (bid, x, y) in enumerate(blast_candidates[:30], start=1):
        elev = sample_elevation(x, y, gt, dem_arr)
        feat = ogr.Feature(bh_defn)
        feat.SetField("hole_id", f"BH{i:03d}")
        feat.SetField("bench_id", str(bid))
        feat.SetField("depth_m", 15.5)
        feat.SetField("diameter_mm", 200.0)
        feat.SetField("elevation", elev)

        pt = ogr.Geometry(ogr.wkbPoint)
        pt.AddPoint_2D(x, y)
        feat.SetGeometry(pt)
        bh_layer.CreateFeature(feat)
        feat = None
    gj_ds = None

    # 3. Tạo lớp 2.5D survey_points (PointZ -> has_z = True) trong openpit_realistic_layers.gpkg
    for i in range(gpkg_ds.GetLayerCount()):
        if gpkg_ds.GetLayerByIndex(i).GetName() == "survey_points":
            gpkg_ds.DeleteLayer(i)
            break

    sp_layer = gpkg_ds.CreateLayer("survey_points", srs=utm48n, geom_type=ogr.wkbPoint25D)
    sp_layer.CreateField(ogr.FieldDefn("point_id", ogr.OFTString))
    sp_layer.CreateField(ogr.FieldDefn("survey_date", ogr.OFTString))
    sp_layer.CreateField(ogr.FieldDefn("elevation", ogr.OFTReal))
    sp_layer.CreateField(ogr.FieldDefn("accuracy_m", ogr.OFTReal))

    sp_defn = sp_layer.GetLayerDefn()
    for i, (x, y) in enumerate(survey_candidates[:15], start=1):
        z = sample_elevation(x, y, gt, dem_arr)
        feat = ogr.Feature(sp_defn)
        feat.SetField("point_id", f"SP{i:03d}")
        feat.SetField("survey_date", "2026-12-14")
        feat.SetField("elevation", z)
        feat.SetField("accuracy_m", 0.05)

        pt_z = ogr.Geometry(ogr.wkbPoint25D)
        pt_z.AddPoint(x, y, z)
        feat.SetGeometry(pt_z)
        sp_layer.CreateFeature(feat)
        feat = None

    gpkg_ds = None
    print(f"Đã tạo {min(len(blast_candidates), 30)} lỗ khoan tại: {GEOJSON_PATH}")
    print(
        f"Đã tạo {min(len(survey_candidates), 15)} điểm khảo sát 2.5D (PointZ) trong: {GPKG_PATH}"
    )


if __name__ == "__main__":
    main()
