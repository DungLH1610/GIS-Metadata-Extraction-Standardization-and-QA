import os
from typing import Optional
from osgeo import ogr

ogr.UseExceptions()


def check_shapefile_sidecars(file_path: str) -> list[dict]:
    """Luật RV06: Kiểm tra tệp phụ bắt buộc (.shx, .dbf) và (.prj) của Shapefile."""
    checks = []
    if os.path.splitext(file_path)[1].lower() != ".shp":
        return checks

    base_path = os.path.splitext(file_path)[0]
    missing_critical = [
        ext for ext in (".shx", ".dbf") if not os.path.isfile(base_path + ext)
    ]
    if missing_critical:
        checks.append(
            {
                "rule_id": "RV06",
                "status": "ERROR",
                "message": f"Thiếu tệp phụ bắt buộc của Shapefile: {', '.join(missing_critical)}",
            }
        )

    if not os.path.isfile(base_path + ".prj"):
        checks.append(
            {
                "rule_id": "RV06",
                "status": "WARNING",
                "message": "Thiếu tệp .prj của Shapefile (có thể dẫn đến mất CRS).",
            }
        )
    return checks


def check_vector_quality(
    file_path: str,
    required_fields: Optional[list[str]] = None,
    id_field: Optional[str] = None,
    expected_geom_type: Optional[str] = None,
) -> list[dict]:
    """Kiểm tra chất lượng (R01, RV01-RV06) cho toàn bộ layer trong một tệp Vector."""
    required_fields = required_fields or []
    sidecar_checks = check_shapefile_sidecars(file_path)

    ds = ogr.Open(file_path)
    results = []

    for i in range(ds.GetLayerCount()):
        layer = ds.GetLayerByIndex(i)
        layer_name = layer.GetName()
        checks = list(sidecar_checks)

        # 1. R01 - Thiếu hệ tọa độ (Missing CRS)
        srs = layer.GetSpatialRef()
        missing_crs = srs is None
        if missing_crs:
            checks.append(
                {
                    "rule_id": "R01",
                    "status": "WARNING",
                    "message": "Layer không khai báo hệ tọa độ (CRS).",
                }
            )

        # Lấy danh sách tên cột hiện có trong layer
        layer_defn = layer.GetLayerDefn()
        existing_fields = {
            layer_defn.GetFieldDefn(idx).GetName()
            for idx in range(layer_defn.GetFieldCount())
        }

        empty_geom_count = 0
        invalid_geom_count = 0
        null_attr_count = 0
        duplicate_id_count = 0
        seen_ids = set()
        observed_geom_types = set()

        # Duyệt qua từng đối tượng (feature) để kiểm tra RV01 -> RV05
        layer.ResetReading()
        for feat in layer:
            geom = feat.GetGeometryRef()

            # 2. RV01 - Hình học rỗng (Empty Geometry)
            if geom is None or geom.IsEmpty():
                empty_geom_count += 1
            else:
                observed_geom_types.add(geom.GetGeometryName())

                # 3. RV02 - Hình học không hợp lệ (Invalid Geometry theo OGC/GEOS)
                if not geom.IsValid():
                    invalid_geom_count += 1

            # 4. RV04 - Giá trị NULL ở trường thuộc tính bắt buộc
            for req_field in required_fields:
                if req_field in existing_fields:
                    if feat.IsFieldNull(req_field) or feat.GetField(req_field) == "":
                        null_attr_count += 1

            # 5. RV05 - Trùng lặp khóa ID nghiệp vụ
            if id_field and id_field in existing_fields:
                if not feat.IsFieldNull(id_field):
                    val = feat.GetField(id_field)
                    if val in seen_ids:
                        duplicate_id_count += 1
                    else:
                        seen_ids.add(val)

        # Ghi nhận các cảnh báo/lỗi phát hiện được
        if empty_geom_count > 0:
            checks.append(
                {
                    "rule_id": "RV01",
                    "status": "ERROR",
                    "message": f"Phát hiện {empty_geom_count} đối tượng có hình học rỗng.",
                }
            )

        if invalid_geom_count > 0:
            checks.append(
                {
                    "rule_id": "RV02",
                    "status": "ERROR",
                    "message": f"Phát hiện {invalid_geom_count} đối tượng có hình học không hợp lệ.",
                }
            )

        # 6. RV03 - Kiểu hình học trộn lẫn (Mixed Geometry) hoặc không khớp kỳ vọng
        if len(observed_geom_types) > 1:
            checks.append(
                {
                    "rule_id": "RV03",
                    "status": "WARNING",
                    "message": f"Layer chứa nhiều kiểu hình học trộn lẫn: {sorted(observed_geom_types)}.",
                }
            )
        elif expected_geom_type and observed_geom_types:
            actual_type = next(iter(observed_geom_types))
            if actual_type.upper() != expected_geom_type.upper():
                checks.append(
                    {
                        "rule_id": "RV03",
                        "status": "WARNING",
                        "message": f"Kiểu hình học '{actual_type}' không khớp kỳ vọng '{expected_geom_type}'.",
                    }
                )

        if null_attr_count > 0:
            checks.append(
                {
                    "rule_id": "RV04",
                    "status": "ERROR",
                    "message": f"Phát hiện {null_attr_count} giá trị NULL ở các trường bắt buộc {required_fields}.",
                }
            )

        if duplicate_id_count > 0:
            checks.append(
                {
                    "rule_id": "RV05",
                    "status": "ERROR",
                    "message": f"Phát hiện {duplicate_id_count} bản ghi trùng lặp khóa '{id_field}'.",
                }
            )

        results.append(
            {
                "layer_name": layer_name,
                "missing_crs": missing_crs,
                "empty_geometry_count": empty_geom_count,
                "invalid_geometry_count": invalid_geom_count,
                "null_attributes_count": null_attr_count,
                "duplicate_id_count": duplicate_id_count,
                "checks": checks,
            }
        )

    ds = None
    return results


if __name__ == "__main__":
    # Chạy thử trên 1 ca PASS và 6 ca FAIL đã tạo ở Ngày 1
    test_cases = [
        ("tests/test_data/Synthetic_OpenPit_v1.gpkg", {}, "PASS case"),
        ("tests/qa_vector_data/missing_crs.gpkg", {}, "R01"),
        ("tests/qa_vector_data/empty_geometry.gpkg", {}, "RV01"),
        ("tests/qa_vector_data/invalid_polygon.gpkg", {}, "RV02"),
        ("tests/qa_vector_data/mixed_geometry.geojson", {}, "RV03"),
        (
            "tests/qa_vector_data/null_attributes.gpkg",
            {"required_fields": ["road_id", "status"]},
            "RV04",
        ),
        (
            "tests/qa_vector_data/duplicate_id.gpkg",
            {"id_field": "hole_id"},
            "RV05",
        ),
    ]

    print("=== KẾT QUẢ CHẠY CODE LÕI VECTOR QA (NGÀY 2 TUẦN 6) ===")
    for path, kwargs, expected_tag in test_cases:
        res_list = check_vector_quality(path, **kwargs)
        for res in res_list:
            rules = [c["rule_id"] for c in res["checks"]]
            status_str = "PASS" if not rules else f"TRIGGERED {rules}"
            print(
                f"[{expected_tag:9}] {os.path.basename(path):24} | "
                f"empty={res['empty_geometry_count']} invalid={res['invalid_geometry_count']} "
                f"null={res['null_attributes_count']} dup={res['duplicate_id_count']} | {status_str}"
            )