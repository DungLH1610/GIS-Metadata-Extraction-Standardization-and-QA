import json
import os
from typing import Optional
from osgeo import ogr

ogr.UseExceptions()


class VectorMetadataExtractor:
    """Trích xuất và chuẩn hóa metadata cho dữ liệu Vector (.gpkg, .shp, .geojson)."""

    SCHEMA_VERSION = "1.0"

    def __init__(
        self,
        file_path: str,
        provenance_type: str = "SYNTHETIC",
        source_url: Optional[str] = None,
    ):
        self.file_path = file_path
        self.provenance_type = provenance_type
        self.source_url = source_url

    def extract(self) -> list[dict]:
        """Đọc tệp vector và trả về danh sách metadata chuẩn 100% theo template."""
        ds = ogr.Open(self.file_path)
        driver_name = ds.GetDriver().GetName()
        file_size_kb = round(os.path.getsize(self.file_path) / 1024, 2)
        dataset_name = os.path.splitext(os.path.basename(self.file_path))[0]

        results = []
        for i in range(ds.GetLayerCount()):
            layer = ds.GetLayerByIndex(i)
            layer_meta = self._extract_layer(layer, dataset_name, driver_name, file_size_kb)
            results.append(layer_meta)

        ds = None  # Đóng nguồn dữ liệu
        return results

    def _extract_layer(
        self, layer, dataset_name: str, driver_name: str, file_size_kb: float
    ) -> dict:
        """Trích xuất metadata cho từng layer khớp 100% metadata_schema_template.json."""
        # 1. Loại hình học & tọa độ Z
        geom_type_code = layer.GetGeomType()
        geom_type_name = ogr.GeometryTypeToName(geom_type_code)
        has_z = ogr.GT_HasZ(geom_type_code) == 1

        # 2. Hệ tọa độ (CRS) - không tự suy đoán nếu thiếu
        srs = layer.GetSpatialRef()
        if srs:
            crs_name = srs.GetName()
            auth_name = srs.GetAuthorityName(None)
            auth_code = srs.GetAuthorityCode(None)
            epsg_code = f"{auth_name}:{auth_code}" if auth_name and auth_code else None
            wkt = srs.ExportToWkt()
            is_projected = srs.IsProjected() == 1
            units = srs.GetLinearUnitsName() if is_projected else srs.GetAngularUnitsName()
        else:
            crs_name = epsg_code = wkt = units = None
            is_projected = False

        # 3. Phạm vi không gian (OGR trả về xmin, xmax, ymin, ymax)
        xmin, xmax, ymin, ymax = layer.GetExtent()

        # 4. Danh sách trường thuộc tính
        layer_defn = layer.GetLayerDefn()
        fields = [
            {
                "name": layer_defn.GetFieldDefn(idx).GetName(),
                "type": layer_defn.GetFieldDefn(idx).GetTypeName(),
            }
            for idx in range(layer_defn.GetFieldCount())
        ]

        return {
            "schema_version": self.SCHEMA_VERSION,
            "identification": {
                "dataset_name": dataset_name,
                "layer_name": layer.GetName(),
                "file_path": self.file_path,
                "file_format": driver_name,
                "file_size_kb": file_size_kb,
                "provenance_type": self.provenance_type,
                "source_url": self.source_url,
            },
            "spatial_reference": {
                "crs_name": crs_name,
                "epsg_code": epsg_code,
                "wkt": wkt,
                "is_projected": is_projected,
                "units": units,
            },
            "extent": {
                "xmin": xmin,
                "ymin": ymin,
                "xmax": xmax,
                "ymax": ymax,
            },
            "schema": {
                "geometry_type": geom_type_name,
                "has_z": has_z,
                "fields": fields,
            },
            "statistics": {
                "feature_count": layer.GetFeatureCount(),
                "raster_width": None,
                "raster_height": None,
                "band_count": None,
                "pixel_resolution": None,
                "nodata_value": None,
                "min_value": None,
                "max_value": None,
            },
            "quality": {
                "missing_crs": srs is None,
                "empty_geometry_count": 0,
                "invalid_geometry_count": 0,
                "null_attributes_count": 0,
                "duplicate_id_count": 0,
                "missing_georeference": False,
                "checks": [],
            },
        }

    def save_to_json(self, output_path: str) -> None:
        """Xuất kết quả trích xuất ra tệp JSON."""
        data = self.extract()
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    sample_file = "tests/test_data/test_1.gpkg"
    extractor = VectorMetadataExtractor(sample_file, provenance_type="SYNTHETIC")
    output_json = "tests/output/sample_vector_metadata.json"
    extractor.save_to_json(output_json)
    print(f"Đã xuất metadata chuẩn 100% schema ra: {output_json}")