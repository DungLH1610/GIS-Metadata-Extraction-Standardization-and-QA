import json
import os
from typing import Optional
from osgeo import gdal

gdal.UseExceptions()


class RasterMetadataExtractor:
    """Trích xuất và chuẩn hóa metadata cho dữ liệu Raster (GeoTIFF)."""

    SCHEMA_VERSION = "1.0"

    def __init__(
        self,
        file_path: str,
        provenance_type: str = "PUBLIC_ORIGINAL",
        source_url: Optional[str] = None,
    ):
        self.file_path = file_path
        self.provenance_type = provenance_type
        self.source_url = source_url

    def extract(self) -> dict:
        """Đọc tệp GeoTIFF và trả về dict metadata chuẩn 100% theo template."""
        ds = gdal.Open(self.file_path, gdal.GA_ReadOnly)

        # 1. Nhận diện cơ bản
        driver_name = ds.GetDriver().ShortName
        file_size_kb = round(os.path.getsize(self.file_path) / 1024, 2)
        dataset_name = os.path.splitext(os.path.basename(self.file_path))[0]
        width = ds.RasterXSize
        height = ds.RasterYSize
        band_count = ds.RasterCount

        # 2. Hệ tọa độ (CRS) - không tự suy đoán nếu thiếu
        srs = ds.GetSpatialRef()
        if srs:
            crs_name = srs.GetName()
            auth_name = srs.GetAuthorityName(None)
            auth_code = srs.GetAuthorityCode(None)
            epsg_code = f"{auth_name}:{auth_code}" if auth_name and auth_code else None
            wkt = srs.ExportToWkt()
            is_projected = srs.IsProjected() == 1
            units = (
                srs.GetLinearUnitsName()
                if is_projected
                else srs.GetAngularUnitsName()
            )
        else:
            crs_name = epsg_code = wkt = units = None
            is_projected = False

        # 3. GeoTransform -> Độ phân giải [res_x, res_y] dương & Extent
        gt = ds.GetGeoTransform()
        missing_georeference = (gt == (0.0, 1.0, 0.0, 0.0, 0.0, 1.0)) and (srs is None)

        if missing_georeference:
            pixel_resolution = None
            xmin = ymin = xmax = ymax = None
        else:
            pixel_resolution = [round(abs(gt[1]), 4), round(abs(gt[5]), 4)]
            x1, y1 = gt[0], gt[3]
            x2 = gt[0] + width * gt[1]
            y2 = gt[3] + height * gt[5]
            xmin, xmax = round(min(x1, x2), 4), round(max(x1, x2), 4)
            ymin, ymax = round(min(y1, y2), 4), round(max(y1, y2), 4)

        # 4. Thống kê Band 1 (exact min/max, bỏ qua NoData/NaN)
        band = ds.GetRasterBand(1)
        nodata_value = band.GetNoDataValue()
        min_val, max_val = band.ComputeRasterMinMax(False)
        min_value = round(float(min_val), 4)
        max_value = round(float(max_val), 4)

        ds = None  # Đóng nguồn dữ liệu

        return {
            "schema_version": self.SCHEMA_VERSION,
            "identification": {
                "dataset_name": dataset_name,
                "layer_name": None,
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
                "geometry_type": None,
                "has_z": None,
                "fields": [],
            },
            "statistics": {
                "feature_count": None,
                "raster_width": width,
                "raster_height": height,
                "band_count": band_count,
                "pixel_resolution": pixel_resolution,
                "nodata_value": nodata_value,
                "min_value": min_value,
                "max_value": max_value,
            },
            "quality": {
                "missing_crs": srs is None,
                "empty_geometry_count": 0,
                "invalid_geometry_count": 0,
                "null_attributes_count": 0,
                "duplicate_id_count": 0,
                "missing_georeference": missing_georeference,
                "checks": [],
            },
        }

    def save_to_json(self, output_path: str) -> None:
        """Xuất kết quả trích xuất ra tệp JSON."""
        data = self.extract()
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    samples = [
        ("tests/test_data/dem_khu_mo.tif", "tests/output/dem_khu_mo_metadata.json"),
        ("tests/test_data/mo_ha_tu.tiff", "tests/output/mo_ha_tu_metadata.json"),
    ]
    for src_path, out_path in samples:
        if os.path.isfile(src_path):
            extractor = RasterMetadataExtractor(src_path)
            extractor.save_to_json(out_path)
            print(f"Đã xuất metadata chuẩn JSON ra: {out_path}")