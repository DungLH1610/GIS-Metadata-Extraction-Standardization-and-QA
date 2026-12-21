# Công cụ Tự động Trích rút, Chuẩn hóa Metadata và Đánh giá Sơ bộ Chất lượng Dữ liệu GIS Phục vụ Mỏ Lộ thiên

Đồ án Tốt nghiệp — Công cụ dòng lệnh (CLI) viết bằng Python và GDAL/OGR giúp quét thư mục dữ liệu GIS mỏ lộ thiên đa định dạng, trích rút & chuẩn hóa metadata về một lược đồ JSON 6 khối thống nhất, đánh giá sơ bộ chất lượng (QA) theo bộ quy tắc nghiệp vụ và xuất báo cáo HTML tĩnh trực quan.

## 1. Phạm vi & Tính năng chính
- **Định dạng hỗ trợ (4/4 định dạng bắt buộc):** GeoPackage (`.gpkg` — hỗ trợ đa lớp), Shapefile (`.shp` — kèm kiểm tra cụm tệp phụ `.shx/.dbf/.prj`), GeoJSON (`.geojson`), GeoTIFF (`.tif`, `.tiff`).
- **Dữ liệu hỗ trợ:** Dữ liệu không gian mỏ lộ thiên 2D và 2.5D (`has_z: true` như `PointZ`).
- **Chuẩn hóa Metadata:** Hợp nhất đầu ra Vector và Raster về lược đồ JSON 6 khối (`identification`, `spatial_reference`, `extent`, `schema`, `statistics`, `quality`) có gắn nhãn nguồn gốc (`provenance_type`).
- **Kiểm tra chất lượng sơ bộ (QA):**
  - *Dùng chung & Hệ thống:* `B01` (tệp hỏng/không đọc được), `B02` (định dạng không hỗ trợ), `R01` (thiếu CRS).
  - *Vector:* `RV01` (hình học rỗng), `RV02` (hình học không hợp lệ), `RV03` (trộn kiểu hình học), `RV04` (NULL trường bắt buộc), `RV05` (trùng khóa ID), `RV06` (thiếu tệp phụ Shapefile).
  - *Raster:* `RR01` (thiếu Georeference), `RR02` (độ phân giải X/Y bất thường), `RR03` (tỷ lệ NoData cao/100%, phân biệt mức `INFO` cho NoData vùng viền), `RR04` (ảnh phẳng `min == max`).
- **Xử lý theo lô (Batch) & Báo cáo:** Duyệt đệ quy thư mục, cô lập lỗi từng tệp (Crash Isolation 100%), xuất JSON tổng hợp và báo cáo HTML tĩnh không phụ thuộc internet.

## 2. Cấu trúc thư mục dự án
```text
.
├── src/                        # Mã nguồn lõi (Extractor, Normalizer, QA Checker, Batch, CLI, HTML Report)
├── tests/                      # Bộ 41 Unit Test tự động và các script đánh giá (Tuần 8, 10, 11)
├── data/
│   ├── 02_realistic_openpit/   # Tầng 2: Bộ dữ liệu bán mô phỏng OpenPit_Realistic_v1 (trên nền DEM Hà Tu)
│   ├── 03_error_cases/         # Bộ 21 ca kiểm thử lỗi (EC01–EC21)
│   ├── 04_expected_results/    # Bảng đáp án chuẩn và kết quả chấm điểm Precision/Recall (Tuần 8)
│   ├── 05_benchmark_results/   # Kết quả đo hiệu năng 10–100–500 tệp & tương thích Tầng 3 (Tuần 10)
│   ├── 06_crosscheck_results/  # Kết quả đối chiếu chéo với ogrinfo, gdalinfo & QGIS (Tuần 11)
│   └── ha_tu_gis_pilot_v1/     # Tầng 3: Bộ dữ liệu công khai độc lập khu vực mỏ Hà Tu
├── metadata_schema_template.json
├── environment.yml
└── README.md
```

## 3. Cài đặt môi trường
Yêu cầu: **Miniconda / Anaconda** (Python 3.11, GDAL/OGR 3.x).

```bash
# 1. Tạo môi trường từ tệp cấu hình
conda env create -f environment.yml

# 2. Kích hoạt môi trường
conda activate gis_env

# 3. Kiểm tra nhanh phiên bản GDAL
python -c "from osgeo import gdal; print('GDAL:', gdal.__version__)"
```

## 4. Hướng dẫn sử dụng (CLI)
Cú pháp chung:
```bash
python src/cli.py --input <thu_muc_du_lieu> --output <tep_json_dau_ra> [--html <tep_html_dau_ra>] [--provenance <SYNTHETIC|PUBLIC_ORIGINAL|PUBLIC_DERIVED>]
```

### Ví dụ chạy nhanh trên 3 kịch bản demo:
1. **Chạy trên bộ dữ liệu bán mô phỏng (`OpenPit_Realistic_v1`):**
```bash
python src/cli.py --input data/02_realistic_openpit/OpenPit_Realistic_v1 --output output/realistic_batch.json --html output/realistic_report.html
```
2. **Chạy trên bộ 21 ca lỗi (`Error Cases`):**
```bash
python src/cli.py --input data/03_error_cases --output output/error_cases_batch.json --html output/error_cases_report.html
```
3. **Chạy trên dữ liệu công khai độc lập (Tầng 3 — `03_public`):**
```bash
python src/cli.py --input data/ha_tu_gis_pilot_v1/data/03_public --output output/public_batch.json --html output/public_report.html --provenance PUBLIC_ORIGINAL
```

## 5. Chạy kiểm thử và tái lập kết quả đánh giá
- **Chạy toàn bộ 41 Unit Test tự động:**
```bash
python -m unittest discover -s tests -v
```
- **Chấm điểm tự động 21 ca lỗi (Precision / Recall):**
```bash
python tests/evaluate_error_cases.py
```
- **Tái lập Benchmark hiệu năng (10 – 100 – 500 tệp):**
```bash
python tests/generate_benchmark_datasets.py
python tests/run_benchmark.py
```
- **Chạy đối chiếu chéo độc lập với `ogrinfo` & `gdalinfo`:**
```bash
python tests/crosscheck_vector.py
python tests/crosscheck_raster.py
```

## 6. Tóm tắt kết quả kiểm thử chính
| Hạng mục kiểm thử | Kết quả đạt được |
| :--- | :--- |
| Unit Test toàn dự án | **41/41 PASS** |
| Phát hiện lỗi QA (21 ca EC01–EC21) | Precision **100%**, Recall **100%**, Crash Isolation **100%** |
| Tích hợp bán mô phỏng (`OpenPit_Realistic_v1`) | **9/9 bản ghi sạch** (4 định dạng, xác nhận `has_z: true`) |
| Tương thích dữ liệu công khai Tầng 3 (`03_public`) | **9/9 bản ghi PASS** (3 hệ tọa độ khác nhau) |
| Đối chiếu chéo độc lập (`ogrinfo` & `gdalinfo`) | Raster **28/28 (100%)**; Vector khớp 100% các tiêu chí cốt lõi |