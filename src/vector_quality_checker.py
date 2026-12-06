import json
import os
from typing import Optional
from osgeo import ogr

ogr.UseExceptions()


class VectorQualityChecker:
    """Kiểm tra chất lượng dữ liệu Vector theo bộ luật R01 và RV01–RV06."""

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

    def _check_shapefile_sidecars(self) -> list[dict]:
        """Luật RV06: Kiểm tra tệp phụ bắt buộc (.shx, .dbf) và (.prj) của Shapefile."""
        checks = []
        if os.path.splitext(self.file_path)[1].lower() != ".shp":
            return checks

        base_path = os.path.splitext(self.file_path)[0]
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

    def _evaluate_layer(self, layer, sidecar_checks: list[dict]) -> dict:
        """Đánh giá 1 layer và trả về đúng cấu trúc khối quality chuẩn 7 khóa."""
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

        layer.ResetReading()
        for feat in layer:
            geom = feat.GetGeometryRef()

            # 2. RV01 - Hình học rỗng
            if geom is None or geom.IsEmpty():
                empty_geom_count += 1
            else:
                observed_geom_types.add(geom.GetGeometryName())

                # 3. RV02 - Hình học không hợp lệ (OGC/GEOS)
                if not geom.IsValid():
                    invalid_geom_count += 1

            # 4. RV04 - Giá trị NULL ở trường bắt buộc
            for req_field in self.required_fields:
                if req_field in existing_fields:
                    if feat.IsFieldNull(req_field) or feat.GetField(req_field) == "":
                        null_attr_count += 1

            # 5. RV05 - Trùng lặp khóa ID nghiệp vụ
            if self.id_field and self.id_field in existing_fields:
                if not feat.IsFieldNull(self.id_field):
                    val = feat.GetField(self.id_field)
                    if val in seen_ids:
                        duplicate_id_count += 1
                    else:
                        seen_ids.add(val)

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

        # 6. RV03 - Kiểu hình học trộn lẫn hoặc không khớp kỳ vọng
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
                    "message": f"Phát hiện {null_attr_count} giá trị NULL ở các trường bắt buộc {self.required_fields}.",
                }
            )

        if duplicate_id_count > 0:
            checks.append(
                {
                    "rule_id": "RV05",
                    "status": "ERROR",
                    "message": f"Phát hiện {duplicate_id_count} bản ghi trùng lặp khóa '{self.id_field}'.",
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
        """Chạy kiểm tra chất lượng cho tất cả layer trong tệp Vector."""
        sidecar_checks = self._check_shapefile_sidecars()
        ds = ogr.Open(self.file_path)
        results = []

        for i in range(ds.GetLayerCount()):
            layer = ds.GetLayerByIndex(i)
            quality_block = self._evaluate_layer(layer, sidecar_checks)
            results.append(
                {
                    "file_path": self.file_path.replace("\\", "/"),
                    "layer_name": layer.GetName(),
                    "status": "PASS" if not quality_block["checks"] else "FAIL",
                    "quality": quality_block,
                }
            )

        ds = None
        return results

    def apply_to_records(self, records: list[dict]) -> list[dict]:
        """Gắn kết quả khối quality vào danh sách bản ghi metadata từ VectorMetadataExtractor."""
        qa_by_layer = {item["layer_name"]: item["quality"] for item in self.check()}
        for rec in records:
            layer_name = rec.get("identification", {}).get("layer_name")
            if layer_name in qa_by_layer:
                rec["quality"] = qa_by_layer[layer_name]
        return records

    def save_to_json(self, output_path: str) -> list[dict]:
        """Xuất báo cáo kiểm tra chất lượng Vector ra tệp JSON."""
        data = self.check()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        return data


if __name__ == "__main__":
    sample_out = "tests/output/vector_qa_sample.json"
    checker = VectorQualityChecker(
        "tests/qa_vector_data/null_attributes.gpkg",
        required_fields=["road_id", "status"],
    )
    report = checker.save_to_json(sample_out)
    print(f"Đã xuất báo cáo QA Vector chuẩn JSON ra: {sample_out}")
    print(f"Layer: {report[0]['layer_name']} | Status: {report[0]['status']}")