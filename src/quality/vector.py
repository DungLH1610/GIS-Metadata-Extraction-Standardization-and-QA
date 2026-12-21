import json
import os
from copy import deepcopy
from typing import Optional
from osgeo import ogr

ogr.UseExceptions()


class VectorQualityChecker:
    """Kiểm tra chất lượng dữ liệu Vector theo bộ luật R01 và RV01–RV06."""

    SUPPORTED_EXTENSIONS = {".gpkg", ".shp", ".geojson"}
    DEFAULT_LAYER_RULES = {
    "haul_roads": {"required_fields": ["road_id", "status"], "id_field": "road_id"},
    "blast_holes": {"required_fields": ["hole_id"], "id_field": "hole_id"},
}

    def __init__(
        self,
        file_path: str,
        required_fields: Optional[list[str]] = None,
        id_field: Optional[str] = None,
        expected_geom_type: Optional[str] = None,
    ):
        self.file_path = file_path
        self.required_fields = required_fields or []
        self.id_field = id_field
        self.expected_geom_type = expected_geom_type

    def _build_error_result(self, rule_id: str, status: str, message: str) -> dict:
        """Tạo kết quả lỗi chuẩn 7 khóa khối quality khi không thể đọc tệp."""
        safe_path = self.file_path.replace("\\", "/") if isinstance(self.file_path, str) else ""
        return {
            "file_path": safe_path,
            "layer_name": None,
            "status": "FAIL",
            "quality": {
                "missing_crs": True,
                "empty_geometry_count": 0,
                "invalid_geometry_count": 0,
                "null_attributes_count": 0,
                "duplicate_id_count": 0,
                "missing_georeference": False,
                "checks": [
                    {"rule_id": rule_id, "status": status, "message": message}
                ],
            },
        }

    def _check_shapefile_sidecars(self) -> tuple[list[dict], bool]:
        """Luật RV06: Kiểm tra tệp phụ bắt buộc (.shx, .dbf) và tùy chọn (.prj) của Shapefile.

        Trả về: (danh sách checks, has_critical_missing)
        """
        checks = []
        has_critical_missing = False
        if os.path.splitext(self.file_path)[1].lower() != ".shp":
            return checks, has_critical_missing

        base_path = os.path.splitext(self.file_path)[0]
        missing_critical = [
            ext for ext in (".shx", ".dbf") if not os.path.isfile(base_path + ext)
        ]
        if missing_critical:
            has_critical_missing = True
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
        return checks, has_critical_missing

    def _evaluate_layer(self, layer, sidecar_checks: list[dict]) -> dict:
        """Đánh giá 1 layer an toàn, bọc try-except ở cấp đối tượng để không crash."""
        checks = list(sidecar_checks)

        # 1. R01 - Thiếu hệ tọa độ (Missing CRS)
        try:
            srs = layer.GetSpatialRef()
        except Exception:
            srs = None

        missing_crs = srs is None
        if missing_crs:
            checks.append(
                {
                    "rule_id": "R01",
                    "status": "WARNING",
                    "message": "Layer không khai báo hệ tọa độ (CRS).",
                }
            )

        existing_fields = set()
        layer_defn = layer.GetLayerDefn()
        if layer_defn:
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
        layer_key = (layer.GetName() or "").strip().lower()
        default_cfg = self.DEFAULT_LAYER_RULES.get(layer_key, {})

        req_fields = (
            self.required_fields
            if self.required_fields
            else default_cfg.get("required_fields", [])
        )
        id_col = self.id_field if self.id_field else default_cfg.get("id_field")
        # Thiếu cột là lỗi cấu trúc RV04; không cộng vào số ô NULL/trùng ID.
        required_columns = set(req_fields)
        if id_col:
            required_columns.add(id_col)
        missing_fields = sorted(required_columns - existing_fields)
        if missing_fields:
            checks.append({
                "rule_id": "RV04", "status": "ERROR",
                "message": f"Thiếu cột bắt buộc trong schema: {', '.join(missing_fields)}.",
            })
        layer.ResetReading()
        for feat in layer:
            if feat is None:
                continue

            # 2. RV01 & RV02 - Kiểm tra hình học rỗng và tính hợp lệ (OGC/GEOS)
            try:
                geom = feat.GetGeometryRef()
                if geom is None or geom.IsEmpty():
                    empty_geom_count += 1
                else:
                    geom_name = geom.GetGeometryName()
                    if geom_name:
                        observed_geom_types.add(geom_name)
                    if not geom.IsValid():
                        invalid_geom_count += 1
            except Exception:
                invalid_geom_count += 1

            # 3. RV04 - Giá trị NULL hoặc chuỗi trắng ở trường bắt buộc
            for req_field in req_fields:
                if req_field in existing_fields:
                    try:
                        if feat.IsFieldNull(req_field):
                            null_attr_count += 1
                        else:
                            val = feat.GetField(req_field)
                            if isinstance(val, str) and val.strip() == "":
                                null_attr_count += 1
                    except Exception:
                        null_attr_count += 1

            # 4. RV05 - Trùng lặp khóa ID nghiệp vụ
            if id_col and id_col in existing_fields:
                try:
                    if not feat.IsFieldNull(id_col):
                        val = feat.GetField(id_col)
                        if val in seen_ids:
                            duplicate_id_count += 1
                        else:
                            seen_ids.add(val)
                except Exception:
                    pass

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

        # 5. RV03 - Kiểu hình học trộn lẫn hoặc không khớp kỳ vọng
        if len(observed_geom_types) > 1:
            checks.append(
                {
                    "rule_id": "RV03",
                    "status": "WARNING",
                    "message": f"Layer chứa nhiều kiểu hình học trộn lẫn: {sorted(observed_geom_types)}.",
                }
            )
        elif self.expected_geom_type and observed_geom_types:
            actual_type = next(iter(observed_geom_types))
            if actual_type.upper() != self.expected_geom_type.upper():
                checks.append(
                    {
                        "rule_id": "RV03",
                        "status": "WARNING",
                        "message": f"Kiểu hình học '{actual_type}' không khớp kỳ vọng '{self.expected_geom_type}'.",
                    }
                )

        if null_attr_count > 0:
            checks.append(
                {
                    "rule_id": "RV04",
                    "status": "ERROR",
                    "message": f"Phát hiện {null_attr_count} giá trị NULL ở các trường bắt buộc {req_fields}.",
                }
            )

        if duplicate_id_count > 0:
            checks.append(
                {
                    "rule_id": "RV05",
                    "status": "ERROR",
                    "message": f"Phát hiện {duplicate_id_count} bản ghi trùng lặp khóa '{id_col}'.",
                }
            )

        return {
            "missing_crs": missing_crs,
            "empty_geometry_count": empty_geom_count,
            "invalid_geometry_count": invalid_geom_count,
            "null_attributes_count": null_attr_count,
            "duplicate_id_count": duplicate_id_count,
            "missing_georeference": False,
            "checks": checks,
        }

    def check(self) -> list[dict]:
        """Chạy kiểm tra chất lượng an toàn, không crash khi gặp tệp lỗi hoặc không tồn tại."""
        # 1. Kiểm tra đường dẫn tệp tồn tại (B01)
        if not self.file_path or not isinstance(self.file_path, str) or not os.path.isfile(self.file_path):
            return [
                self._build_error_result(
                    "B01", "ERROR", f"Không tìm thấy tệp vector: {self.file_path}"
                )
            ]

        # 2. Kiểm tra định dạng hỗ trợ (B02)
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            return [
                self._build_error_result(
                    "B02",
                    "UNSUPPORTED",
                    f"Định dạng '{ext}' không thuộc nhóm Vector hỗ trợ (.gpkg, .shp, .geojson).",
                )
            ]

        # 3. Kiểm tra tệp phụ Shapefile trước khi mở bằng OGR (RV06)
        sidecar_checks, has_critical_missing = self._check_shapefile_sidecars()
        if has_critical_missing:
            err_check = sidecar_checks[0]
            return [
                self._build_error_result(
                    err_check["rule_id"], err_check["status"], err_check["message"]
                )
            ]

        # 4. Mở tệp bằng GDAL/OGR trong try-except-finally
        ds = None
        try:
            ds = ogr.Open(self.file_path)
            if ds is None:
                return [
                    self._build_error_result(
                        "B01", "ERROR", "GDAL/OGR không thể mở tệp (tệp có thể bị hỏng)."
                    )
                ]

            layer_count = ds.GetLayerCount()
            if layer_count == 0:
                return [
                    self._build_error_result(
                        "B01", "WARNING", "Tệp hợp lệ nhưng không chứa layer nào."
                    )
                ]

            results = []
            for i in range(layer_count):
                layer = ds.GetLayerByIndex(i)
                if layer is None:
                    continue
                quality_block = self._evaluate_layer(layer, sidecar_checks)
                results.append(
                    {
                        "file_path": self.file_path.replace("\\", "/"),
                        "layer_name": layer.GetName(),
                        "status": "PASS" if not quality_block["checks"] else "FAIL",
                        "quality": quality_block,
                    }
                )
            return results

        except Exception as e:
            return [
                self._build_error_result(
                    "B01", "ERROR", f"Lỗi không mong muốn khi kiểm tra chất lượng Vector: {e}"
                )
            ]
        finally:
            ds = None  # Luôn giải phóng tài nguyên tệp

    def apply_to_records(self, records: list[dict]) -> list[dict]:
        """Gắn kết quả khối quality vào danh sách bản ghi metadata từ VectorMetadataExtractor."""
        if not isinstance(records, list) or not records:
            return records

        qa_results = self.check()
        qa_by_layer = {
            item["layer_name"]: item["quality"]
            for item in qa_results
            if item.get("layer_name") is not None
        }
        file_quality = next(
            (item["quality"] for item in qa_results if item.get("layer_name") is None),
            None,
        )
        for rec in records:
            layer_name = rec.get("identification", {}).get("layer_name")
            if file_quality is not None:
                # Lỗi mở lại tệp phải tới mọi layer, không dùng chung dict mutable.
                rec["quality"] = deepcopy(file_quality)
            elif layer_name in qa_by_layer:
                rec["quality"] = qa_by_layer[layer_name]
        return records

    def save_to_json(self, output_path: str) -> list[dict]:
        """Xuất báo cáo kiểm tra chất lượng Vector ra tệp JSON an toàn."""
        if not output_path or os.path.isdir(output_path):
            raise IsADirectoryError(
                f"Đường dẫn đầu ra phải là tên tệp JSON, không phải thư mục: {output_path}"
            )
        data = self.check()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        return data


if __name__ == "__main__":
    # Thử nghiệm nhanh cả tệp chuẩn lẫn các ca ngoại lệ (đảm bảo không crash)
    exception_cases = [
        ("tests/test_data/test_1.gpkg", "Tệp sạch (PASS)"),
        ("tests/qa_vector_data/khong_ton_tai.gpkg", "Không tồn tại (B01)"),
        ("tests/test_data/dem_khu_mo.tif", "Sai định dạng Raster (B02)"),
        ("tests/qa_vector_data/null_attributes.gpkg", "Tệp lỗi QA (RV04)"),
    ]
    print("=== KIỂM THỬ XỬ LÝ NGOẠI LỆ VECTOR QA (NGÀY 4 TUẦN 6) ===")
    for path, label in exception_cases:
        kwargs = {"required_fields": ["road_id", "status"]} if "null_attributes" in path else {}
        res = VectorQualityChecker(path, **kwargs).check()
        first_checks = res[0]["quality"]["checks"]
        rules = [f"{c['rule_id']} ({c['status']})" for c in first_checks]
        print(f"[{label:26}] Layers: {len(res)} | Status: {res[0]['status']:4} | Checks: {rules}")
