import os
import sys

# Đảm bảo import được thư mục src khi chạy trực tiếp bằng nút Play trên VS Code
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_extractor import VectorMetadataExtractor
from src.raster_extractor import RasterMetadataExtractor
from src.normalizer import MetadataNormalizer

VECTOR_EXTENSIONS = {".gpkg", ".shp", ".geojson"}
RASTER_EXTENSIONS = {".tif", ".tiff"}

# Các tệp phụ đi kèm của Shapefile / QGIS / GDAL cần bỏ qua âm thầm khi quét
IGNORED_SIDECAR_EXTENSIONS = {
    ".shx", ".dbf", ".prj", ".cpg", ".qmd", ".sbn", ".sbx",
    ".qpj", ".fix", ".ovr", ".tfw", ".xml", ".gpkg-shm", ".gpkg-wal",
}


def scan_and_extract(input_dir: str) -> dict:
    """Quét đệ quy thư mục, trích xuất và chuẩn hóa metadata cho toàn bộ dữ liệu GIS."""
    datasets = []
    unsupported_files = []
    total_gis_files = 0

    for root, _, files in os.walk(input_dir):
        for filename in sorted(files):
            full_path = os.path.join(root, filename)
            ext = os.path.splitext(filename)[1].lower()

            # Bỏ qua tệp phụ GIS (kể cả đuôi kép như .aux.xml)
            if ext in IGNORED_SIDECAR_EXTENSIONS or filename.lower().endswith(".aux.xml"):
                continue

            if ext in VECTOR_EXTENSIONS:
                total_gis_files += 1
                raw_records = VectorMetadataExtractor(full_path).extract()
                for rec in raw_records:
                    datasets.append(MetadataNormalizer.normalize(rec, data_type="vector"))

            elif ext in RASTER_EXTENSIONS:
                total_gis_files += 1
                raw_record = RasterMetadataExtractor(full_path).extract()
                datasets.append(MetadataNormalizer.normalize(raw_record, data_type="raster"))

            else:
                unsupported_files.append(full_path.replace("\\", "/"))

    return {
        "total_gis_files": total_gis_files,
        "datasets": datasets,
        "unsupported_files": unsupported_files,
    }


if __name__ == "__main__":
    test_dir = "tests/batch_test_data"
    result = scan_and_extract(test_dir)

    print(f"=== KẾT QUẢ QUÉT THƯ MỤC: {test_dir} ===")
    print(f"Tổng số tệp GIS đã quét : {result['total_gis_files']}")
    print(f"Tổng số bản ghi (layers): {len(result['datasets'])}")
    print(f"Tệp không hỗ trợ        : {result['unsupported_files']}\n")

    for idx, item in enumerate(result["datasets"], start=1):
        ident = item["identification"]
        srs = item["spatial_reference"]
        checks = item["quality"]["checks"]
        status = checks[0]["rule_id"] + " (" + checks[0]["status"] + ")" if checks else "OK"
        print(
            f"[{idx}] {ident['data_type'].upper():6} | {ident['file_format']:10} | "
            f"Layer: {str(ident['layer_name']):15} | CRS: {str(srs['epsg_code']):10} | "
            f"Units: {str(srs['units']):7} | Status: {status}"
        )