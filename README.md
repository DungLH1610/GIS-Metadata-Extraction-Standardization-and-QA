# Công cụ Tự động Trích rút, Chuẩn hóa Metadata và Đánh giá Sơ bộ Chất lượng Dữ liệu GIS Phục vụ Mỏ Lộ thiên

Đồ án Tốt nghiệp — Công cụ dòng lệnh (CLI) viết bằng Python và GDAL/OGR giúp quét thư mục dữ liệu GIS mỏ lộ thiên đa định dạng, trích rút & chuẩn hóa metadata về một lược đồ JSON 6 khối thống nhất, đánh giá sơ bộ chất lượng (QA) theo bộ quy tắc nghiệp vụ và xuất báo cáo HTML tĩnh trực quan.

**Tra cứu nhanh:** [Lịch sử thao tác](HISTORY.md) · [Chỉ mục code](docs/CODE_INDEX.md) · [Context dự án](CONTEXT.md) · [Quy ước agent](AGENTS.md) · [Rà soát code](docs/CODE_REVIEW.md) · [Cấu trúc mới và cách review](docs/REORGANIZATION.md). Context chi tiết đặt tại `src/`, `tests/`, `scripts/`, `data/`; chỉ đọc phần liên quan đến tác vụ.

## 1. Phạm vi & Tính năng chính
- **Định dạng hỗ trợ (4/4 định dạng bắt buộc):** GeoPackage (`.gpkg` — hỗ trợ đa lớp), Shapefile (`.shp` — kèm kiểm tra cụm tệp phụ `.shx/.dbf/.prj`), GeoJSON (`.geojson`), GeoTIFF (`.tif`, `.tiff`).
- **Dữ liệu hỗ trợ:** Dữ liệu không gian mỏ lộ thiên 2D và 2.5D (`has_z: true` như `PointZ`).
- **Chuẩn hóa Metadata:** Hợp nhất đầu ra Vector và Raster về lược đồ JSON 6 khối (`identification`, `spatial_reference`, `extent`, `schema`, `statistics`, `quality`) có gắn nhãn nguồn gốc (`provenance_type`).
- **Kiểm tra chất lượng sơ bộ (QA):**
  - *Dùng chung & Hệ thống:* `B01` (tệp hỏng/không đọc được), `B02` (định dạng không hỗ trợ), `R01` (thiếu CRS).
  - *Vector:* `RV01` (hình học rỗng), `RV02` (hình học không hợp lệ), `RV03` (trộn kiểu hình học), `RV04` (thiếu cột bắt buộc/ID hoặc ô NULL), `RV05` (trùng khóa ID), `RV06` (thiếu tệp phụ Shapefile).
  - *Raster:* `RR01` (thiếu Georeference), `RR02` (độ phân giải X/Y bất thường), `RR03` (tỷ lệ NoData cao/100%, phân biệt mức `INFO` cho NoData vùng viền), `RR04` (ảnh phẳng `min == max`).
- **Xử lý theo lô (Batch) & Báo cáo:** Duyệt đệ quy thư mục, cô lập lỗi từng tệp, xuất JSON tổng hợp và báo cáo HTML tĩnh không phụ thuộc internet.

## 2. Cấu trúc thư mục dự án
```text
.
├── src/                       # CLI, batch, normalizer và adapter import cũ
│   ├── extractors/            # Đọc metadata vector/raster
│   ├── quality/               # Luật QA vector/raster
│   └── reports/               # Báo cáo HTML tĩnh
├── tests/                     # 90 unit test + fixture/expected/output
├── scripts/                   # 12 script sinh dữ liệu, đánh giá, benchmark/crosscheck
├── data/
│   ├── 02_realistic_openpit/   # Tầng 2: Bộ dữ liệu bán mô phỏng OpenPit_Realistic_v1 (trên nền DEM Hà Tu)
│   ├── 03_error_cases/         # Bộ 21 ca kiểm thử lỗi (EC01–EC21)
│   ├── 04_expected_results/    # Bảng đáp án chuẩn và kết quả chấm điểm Precision/Recall (Tuần 8)
│   ├── 05_benchmark_results/   # Kết quả đo hiệu năng 10–100–500 tệp & tương thích Tầng 3 (Tuần 10)
│   ├── 06_crosscheck_results/  # Kết quả đối chiếu chéo với ogrinfo, gdalinfo & QGIS (Tuần 11)
│   └── ha_tu_gis_pilot_v1/     # Tầng 3: nguồn được dẫn trong báo cáo, hiện chưa có trong checkout
├── docs/                      # Chỉ mục code và kết quả rà soát
├── AGENTS.md                  # Quy ước đọc/sửa repository cho agent
├── CONTEXT.md                 # Trạng thái và đường dẫn tới context theo tác vụ
├── metadata_schema_template.json
└── README.md
```

## 3. Cài đặt môi trường
Runtime đã kiểm chứng: Python 3.12.16 / GDAL 3.13.3 / NumPy 2.5.4 đi kèm QGIS. Cấu hình và lệnh đầy đủ tại [DEVELOPMENT.md](docs/DEVELOPMENT.md); phiên bản lưu trong [runtime.json](runtime.json).

```powershell
# Dùng Python GIS; cài công cụ riêng trong repo
python -B -m pip install --target .devtools -r requirements-dev.txt
python -B -X utf8 scripts/check.py --strict-runtime
```

[environment.yml](environment.yml) là recipe Conda theo phiên bản đã đo, chưa phải lockfile build và chưa xác minh bằng một lần tạo Conda mới. Người dùng QGIS chạy qua `python-qgis-ltr.bat` theo hướng dẫn để giữ cấu hình DLL/PATH. Không cài pip GDAL đè lên runtime QGIS.

## 4. Hướng dẫn sử dụng (CLI)
Cú pháp chung:
```bash
python -m src --input <thu_muc_du_lieu> --output <tep_json_dau_ra> [--html <tep_html_dau_ra>] [--provenance <SYNTHETIC|PUBLIC_ORIGINAL|PUBLIC_DERIVED>]
```

Lệnh cũ `python src/cli.py ...` vẫn được hỗ trợ. Implementation của script thực nghiệm ở `scripts/`; 12 lệnh cũ `python tests/<script>.py` vẫn được chuyển tiếp. Tham số, giá trị mặc định, mã thoát và dữ liệu đầu vào/đầu ra được giữ nguyên.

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

   Cần bổ sung đúng dữ liệu nguồn trước; đường dẫn bên dưới hiện chưa tồn tại trong checkout này.
```bash
python src/cli.py --input data/ha_tu_gis_pilot_v1/data/03_public --output output/public_batch.json --html output/public_report.html --provenance PUBLIC_ORIGINAL
```

## 5. Chạy kiểm thử và tái lập kết quả đánh giá
- **Chạy toàn bộ 90 Unit Test tự động:**
```bash
python -B -X utf8 -m unittest discover -s tests -v
```
- **Chấm điểm tự động 21 ca lỗi (Precision / Recall):**

Lệnh dưới tạo lại JSON trước khi chấm và cập nhật các báo cáo đã lưu trong `data/04_expected_results/`. Nếu chỉ kiểm tra code, dùng đầu ra tạm theo [tests/CONTEXT.md](tests/CONTEXT.md).

```bash
python src/cli.py --input data/03_error_cases --output data/04_expected_results/error_cases_batch.json --html data/04_expected_results/error_cases_report.html
python scripts/evaluate_error_cases.py
```
- **Tái lập Benchmark hiệu năng (10 – 100 – 500 tệp):**
```bash
python scripts/generate_benchmark_datasets.py
python scripts/run_benchmark.py
```
- **Chạy đối chiếu chéo độc lập với `ogrinfo` & `gdalinfo`:**
```bash
python scripts/crosscheck_vector.py
python scripts/crosscheck_raster.py
```

## 6. Tóm tắt kết quả kiểm thử chính

Ngày 21/12/2026 đã xác minh **90/90 unit test** sau tổ chức lại code (gồm 49 test mới về tương thích, hồi quy, pipeline, generator, runner, schema, đo lường và đọc raster theo khối), đồng thời chạy lại bộ **21/21 ca lỗi** với evaluator tại đường dẫn mới. Benchmark, Tầng 3 và crosscheck trong bảng là kết quả lịch sử. Lượt kiểm chứng mới được ghi riêng trong [VALIDATION.md](docs/VALIDATION.md); nguồn nghiệm thu Tầng 3 đã được xác minh ngoài repository (H025), còn baseline hiệu năng cô lập chưa có. Bảy lỗi ca biên trong [CODE_REVIEW.md](docs/CODE_REVIEW.md) đã sửa và có test hồi quy. Evaluator tính độ phủ kết quả; không suy ra crash isolation từ JSON đã lưu.

| Hạng mục kiểm thử | Kết quả đạt được |
| :--- | :--- |
| Unit Test toàn dự án | **90/90 PASS** |
| Phát hiện lỗi QA (21 ca EC01–EC21) | Precision **100%**, Recall **100%**, **21/21** ca khớp; pipeline chạy hoàn tất |
| Tích hợp bán mô phỏng (`OpenPit_Realistic_v1`) | **9/9 bản ghi sạch** (4 định dạng, xác nhận `has_z: true`) |
| Tương thích dữ liệu công khai Tầng 3 (`03_public`) | **9/9 bản ghi PASS** (3 hệ tọa độ khác nhau) |
| Đối chiếu chéo độc lập (`ogrinfo` & `gdalinfo`) | Raster **28/28 (100%)**; Vector khớp 100% các tiêu chí cốt lõi |

Hợp đồng JSON hiện hành và các ngoại lệ tương thích: [SCHEMA.md](docs/SCHEMA.md).

## 7. Yêu cầu, nghiệm thu và UML

Tra [chỉ mục tài liệu](docs/CONTEXT.md), [requirements](docs/REQUIREMENTS.md), [kịch bản kiểm thử](docs/TEST_SCENARIO.md), [báo cáo thực thi](docs/TEST_EXECUTION_REPORT.md), [ma trận truy vết](docs/TEST_TRACEABILITY.md) và [hướng dẫn UML](docs/UML_GUIDE.md). Bằng chứng nghiệm thu được lưu trong Git; nguồn GIS ngoài repository phải được cấp riêng.
