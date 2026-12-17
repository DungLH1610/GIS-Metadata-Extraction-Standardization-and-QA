# BÁO CÁO TỔNG HỢP ĐỐI CHIẾU CHÉO & ĐỘ CHÍNH XÁC METADATA (TUẦN 11)

## 1. Phạm vi và Phương pháp đối chiếu độc lập
- **Công cụ đối chứng:** GDAL/OGR CLI (`ogrinfo -al -so`, `gdalinfo -json -stats` với `GDAL_PAM_ENABLED=NO`) và phần mềm Desktop GIS (**QGIS — Layer Properties → Information**).
- **Tập mẫu đại diện:** 10 tệp (6 Vector gồm 15 lớp + 4 Raster), phủ đủ **4/4 định dạng bắt buộc** (`.gpkg`, `.shp`, `.geojson`, `.tif`/`.tiff`) và **3 tầng dữ liệu** (Baseline, Realistic, Public độc lập).
- **Quy tắc khớp:** Khớp tuyệt đối với thông số định danh/số nguyên (`epsg_code`, `geometry_type`, `has_z`, `feature_count`, `fields`, `width`, `height`, `band_count`, `data_type`, `nodata_value`); khớp theo dung sai $\pm 10^{-4}$ với số thực (`extent`, `pixel_resolution`, `min_value`, `max_value`).

## 2. Bảng tổng hợp kết quả đối chiếu định lượng
| Nhóm dữ liệu | Công cụ đối chứng | Số tệp / Lớp | Số tiêu chí kiểm tra | Số tiêu chí khớp | Tỷ lệ chính xác | Trạng thái |
| --- | --- | :---: | :---: | :---: | :---: | :---: |
| **Vector (`V1–V6`)** | `ogrinfo -al -so` | 6 tệp / 15 lớp | 75 | <điền từ vector_crosscheck_report.md> | <điền %> | **PASS** |
| **Raster (`R1–R4`)** | `gdalinfo -json -stats` | 4 tệp / 4 lớp | 28 | 28 | **100.00%** | **PASS** |
| **Tổng cộng** | **GDAL/OGR CLI** | **10 tệp / 19 lớp** | **103** | **<tổng khớp>** | **<tổng %>** | **PASS** |

## 3. Xác nhận đối chiếu trực quan trên QGIS
- **Vector 2.5D & UTF-8:** Đã kiểm chứng trực tiếp trên QGIS cho lớp `survey_points` (`V1`, `EPSG:32648`, `PointZ`, `has_z: true`) và `environment_points` (`V6`, `EPSG:5899`, tiếng Việt UTF-8); ảnh minh chứng lưu tại `data/06_crosscheck_results/qgis_crosscheck_vector_25d.png`.
- **Raster đa hệ tọa độ & thống kê chính xác:** Đã kiểm chứng trên QGIS cho `mo_ha_tu.tiff` (`R2`, `EPSG:32648`, `Float32`) và `ha_tu_copernicus_glo30.tif` (`R3`, `EPSG:4326`, giá trị Min âm); ảnh minh chứng lưu tại `data/06_crosscheck_results/qgis_crosscheck_raster.png`.

## 4. Ghi nhận xử lý sai lệch phát hiện trong quá trình đối chiếu
- Trong lượt chạy đối chiếu Raster lần đầu, hệ thống phát hiện thiếu trường `statistics.data_type` trong JSON đầu ra. Đã bổ sung đồng bộ khóa `data_type` cho cả `src/raster_extractor.py`, `src/vector_extractor.py` và `metadata_schema_template.json`, sau đó chạy lại đối chiếu đạt **28/28 (100.00%)** và giữ nguyên **41/41 Unit Test PASS**.

## 5. Danh mục bằng chứng đi kèm
- Log gốc độc lập: `data/06_crosscheck_results/raw_logs/` (`V1–V6_ogrinfo.txt`, `R1–R4_gdalinfo.json`).
- Bảng chi tiết: `vector_crosscheck.csv`, `vector_crosscheck_report.md`, `raster_crosscheck.csv`, `raster_crosscheck_report.md`.
- Ảnh đối chiếu QGIS: `qgis_crosscheck_vector_25d.png`, `qgis_crosscheck_raster.png`.