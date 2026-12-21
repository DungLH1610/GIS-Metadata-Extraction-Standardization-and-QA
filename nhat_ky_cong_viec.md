# NHẬT KÝ CÔNG VIỆC ĐỒ ÁN TỐT NGHIỆP (12 TUẦN)

- **Đề tài:** Xây dựng công cụ tự động trích rút, chuẩn hóa metadata và đánh giá sơ bộ chất lượng dữ liệu GIS phục vụ mỏ lộ thiên.
- **Phạm vi khóa:** Công cụ dòng lệnh (CLI) bằng Python & GDAL/OGR, hỗ trợ 4 định dạng bắt buộc (`.gpkg`, `.shp`, `.geojson`, `.tif`/`.tiff`), dữ liệu 2D/2.5D (`has_z`), xuất JSON chuẩn hóa 6 khối và báo cáo HTML tĩnh.
- **Trạng thái hiện tại:** Đã hoàn thành **Tuần 1 – Tuần 11** (Đóng băng mã nguồn `v1.0.0`, 41/41 Unit Test `PASS`).

---

## GIAI ĐOẠN 1: CHUẨN BỊ & THIẾT KẾ (TUẦN 1 – TUẦN 2)

### Tuần 1: Khảo sát bài toán, khóa phạm vi & Thu thập dữ liệu sớm
- [x] **Ngày 1:** Cài đặt môi trường làm việc (VS Code, Miniconda `gis_env`, Python, GDAL/OGR, QGIS) và khởi tạo repository GitHub.
- [x] **Ngày 2:** Khảo sát bản chất 4 định dạng bắt buộc (Shapefile, GeoPackage, GeoJSON, GeoTIFF) qua các tệp ví dụ trên QGIS.
- [x] **Ngày 3:** Chốt danh sách các trường metadata mục tiêu cần trích xuất và tiêu chí kiểm tra chất lượng sơ bộ (bao gồm thiếu CRS/Georeference) cho Vector và Raster (`danh_sach_metadata_muc_tieu.txt`).
- [x] **Ngày 4:** Thu thập sớm dữ liệu nền công khai (tải tệp DEM GeoTIFF chuẩn `dem_khu_mo.tif`, `mo_ha_tu.tiff` và khảo sát dữ liệu mở).
- [x] **Ngày 5:** Soạn thảo tài liệu *Đặc tả bài toán và Phạm vi đồ án* (`dac_ta_va_pham_vi.md`), chốt cứng giới hạn phạm vi (không mỏ hầm lò, không 3D địa chất, không GUI phức tạp).

### Tuần 2: Thiết kế Metadata Schema & Tạo bộ dữ liệu mô phỏng cơ sở (`Synthetic_OpenPit_v1`)
- [x] **Ngày 1:** Thiết kế cấu trúc JSON chuẩn hóa 6 khối (`identification`, `spatial_reference`, `extent`, `schema`, `statistics`, `quality`) trong `metadata_schema_template.json`.
- [x] **Ngày 2:** Tạo dự án QGIS và số hóa các lớp vùng cơ bản (`mine_boundary`, `pit_boundary`, `benches`, `stockpiles`) vào `Synthetic_OpenPit_v1.gpkg`.
- [x] **Ngày 3:** Bổ sung lớp đường vận tải (`haul_roads` — `LineString`) và mạng lưới lỗ khoan (`blast_holes` — `Point`) hoàn thiện bộ lớp Vector cơ sở.
- [x] **Ngày 4:** Tích hợp tệp Raster DEM vào bộ dữ liệu thử nghiệm cơ sở và kiểm tra hệ tọa độ/phạm vi không gian.
- [x] **Ngày 5:** Lập bảng đáp án đối chứng độc lập (`ground_truth.md`) ghi nhận số đối tượng, CRS, bounding box và cấu trúc trường; chốt Giai đoạn 1.

---

## GIAI ĐOẠN 2: PHÁT TRIỂN CORE PIPELINE (TUẦN 3 – TUẦN 7)

### Tuần 3: Phát triển Module đọc Vector (`VectorMetadataExtractor`)
- [x] **Ngày 1:** Chuẩn bị bộ Test Case Vector (`.gpkg`, `.shp`, `.geojson`) và bảng đáp án kỳ vọng (TDD).
- [x] **Ngày 2:** Viết mã lõi Python/OGR đọc đa lớp GeoPackage, Shapefile và GeoJSON, trích xuất CRS, loại hình học (`has_z`), extent, schema trường và feature count.
- [x] **Ngày 3:** Đóng gói thành lớp `VectorMetadataExtractor` (`src/vector_extractor.py`), ánh xạ đầu ra khớp lược đồ JSON 6 khối.
- [x] **Ngày 4:** Bổ sung xử lý ngoại lệ chống crash (tệp không tồn tại, tệp hỏng `B01`, định dạng không hỗ trợ `B02`, giải phóng tài nguyên OGR).
- [x] **Ngày 5:** Viết và chạy Unit Test tự động (`tests/test_vector_extractor.py` — 5/5 PASS), đối chiếu khớp 100% với Ground Truth và commit chốt nhánh `tuan_3`.

### Tuần 4: Phát triển Module đọc Raster (`RasterMetadataExtractor`)
- [x] **Ngày 1:** Chuẩn bị bộ Test Case Raster (GeoTIFF mô phỏng và DEM công khai) kèm đáp án kỳ vọng từ `gdalinfo`.
- [x] **Ngày 2:** Viết mã lõi Python/GDAL đọc GeoTIFF, trích xuất kích thước (width/height), số band, độ phân giải pixel, extent, NoData, thống kê min/max chính xác và CRS.
- [x] **Ngày 3:** Đóng gói thành lớp `RasterMetadataExtractor` (`src/raster_extractor.py`) khớp lược đồ JSON 6 khối thống nhất.
- [x] **Ngày 4:** Bổ sung xử lý ngoại lệ chống crash (tệp hỏng, không có geotransform/projection, band rỗng, đóng dataset trong khối `finally`).
- [x] **Ngày 5:** Viết và chạy Unit Test tự động (`tests/test_raster_extractor.py` — 6/6 PASS, tổng 11/11 PASS) và commit chốt nhánh `tuan_4`.

### Tuần 5: Chuẩn hóa Metadata, Xử lý Batch & Giao diện CLI
- [x] **Ngày 1:** Chuẩn bị thư mục Test Case hỗn hợp (`tests/batch_test_data/` gồm đủ 4 định dạng, thư mục con, tệp hỏng `corrupt.tif`, tệp nhiễu `.txt`) và đáp án `batch_expected.json`.
- [x] **Ngày 2:** Xây dựng bộ chuẩn hóa `src/normalizer.py` hợp nhất đầu ra Vector/Raster, chuẩn hóa tên trường, mã EPSG và gắn nhãn nguồn gốc (`provenance_type`).
- [x] **Ngày 3:** Xây dựng `src/batch_processor.py` (quét đệ quy thư mục, bỏ qua tệp phụ Shapefile, cô lập lỗi từng tệp) và công cụ dòng lệnh `src/cli.py`.
- [x] **Ngày 4:** Hoàn thiện xử lý ngoại lệ cấp lô (Crash Isolation 100%, kiểm tra đường dẫn đầu vào/đầu ra, mã thoát CLI chuẩn).
- [x] **Ngày 5:** Viết và chạy Unit Test tự động cho Normalizer/Batch/CLI (7/7 PASS, tổng 18/18 PASS) và commit chốt nhánh `tuan_5`.

### Tuần 6: Phát triển Module Kiểm tra chất lượng Vector (`VectorQualityChecker`)
- [x] **Ngày 1:** Thiết kế bộ Test Case lỗi Vector phủ đủ các luật `R01`, `RV01–RV06` và bảng đáp án kỳ vọng.
- [x] **Ngày 2:** Viết mã lõi kiểm tra thiếu CRS (`R01`), hình học rỗng (`RV01`), đa giác tự cắt/không hợp lệ (`RV02`), trộn kiểu hình học (`RV03`), NULL trường bắt buộc (`RV04`), trùng ID (`RV05`) và thiếu tệp phụ Shapefile (`RV06`).
- [x] **Ngày 3:** Đóng gói thành lớp `VectorQualityChecker` (`src/vector_quality_checker.py`) và tích hợp trực tiếp vào `BatchMetadataProcessor`.
- [x] **Ngày 4:** Bổ sung xử lý ngoại lệ chống crash khi kiểm tra tệp lỗi cấu trúc hoặc Shapefile thiếu `.dbf`/`.shx`.
- [x] **Ngày 5:** Viết và chạy Unit Test tự động (10/10 PASS, tổng 28/28 PASS) và commit chốt nhánh `tuan_6`.

### Tuần 7: Phát triển Module Kiểm tra chất lượng Raster & Báo cáo HTML tĩnh
- [x] **Ngày 1:** Tạo bộ 7 tệp GeoTIFF kiểm thử QA (`tests/qa_raster_data/`) phủ đủ `R01`, `RR01–RR04` (bao gồm ca đối chứng NoData vùng viền mức `INFO`) và đáp án `raster_qa_expected.json`.
- [x] **Ngày 2:** Viết mã lõi kiểm tra thiếu CRS (`R01`), thiếu Georeference (`RR01`), độ phân giải lệch (`RR02`), tỷ lệ NoData cao/100% (`RR03`) và ảnh phẳng `min == max` (`RR04`).
- [x] **Ngày 3:** Đóng gói `src/raster_quality_checker.py`, xây dựng `src/html_report_generator.py` sinh báo cáo HTML tĩnh trực quan và tích hợp cờ `--html` vào `src/cli.py`.
- [x] **Ngày 4:** Hoàn thiện xử lý ngoại lệ chống crash cho cả QA Raster (`B01`, `B02`, tệp hỏng) và xuất HTML (thoát ký tự chống XSS, kiểm tra JSON lỗi/đường dẫn sai).
- [x] **Ngày 5:** Viết Unit Test tự động (`tests/test_raster_quality_and_report.py`) phủ đủ 5 luật QA Raster, DEM thực tế `mo_ha_tu.tiff`, báo cáo HTML tĩnh và cờ `--html` trên CLI (13/13 PASS, tổng **41/41 PASS** toàn dự án), hoàn thành Tuần 7 và Giai đoạn 2 (Core Pipeline).

---

## GIAI ĐOẠN 3: KIỂM THỬ & ĐÁNH GIÁ (TUẦN 8 – TUẦN 10)

### Tuần 8: Xây dựng bộ dữ liệu kiểm thử lỗi (`Error Cases`)
- [x] **Ngày 1:** Tạo nhánh `tuan_8`, dựng cấu trúc thư mục `data/03_error_cases/` và `data/04_expected_results/`, chốt ma trận 21 ca kiểm thử lỗi (`ERROR_CASES_PLAN.md`) và bảng đáp án chuẩn `expected_qa_findings.csv`.
- [x] **Ngày 2:** Viết script `tests/create_error_cases_vector.py` sinh 10 ca kiểm thử Vector (`EC01–EC10`) trong `data/03_error_cases/vector_errors/` và xác nhận khớp 100% với `expected_qa_findings.csv`.
- [x] **Ngày 3:** Viết script `tests/create_error_cases_raster_and_system.py` sinh 8 ca Raster (`EC11–EC18`) và 3 ca System (`EC19–EC21`), hoàn thiện đủ 21/21 tệp kiểm thử lỗi trong `data/03_error_cases/`.
- [x] **Ngày 4:** Bổ sung `DEFAULT_LAYER_RULES` cho `VectorQualityChecker`, chạy kiểm thử tích hợp CLI trên toàn bộ 21 ca lỗi (`data/03_error_cases/`), xác nhận Crash Isolation 100%, xuất báo cáo JSON/HTML và giữ nguyên 41/41 Unit Test `PASS`.
- [x] **Ngày 5:** Đồng bộ mã luật `RV06`, viết script đối chiếu tự động (`tests/evaluate_error_cases.py`), xuất bảng đánh giá định lượng (`data/04_expected_results/qa_evaluation_summary.md`) đạt **21/21 khớp (Precision = 100%, Recall = 100%, Crash Isolation = 100%)**, giữ nguyên 41/41 Unit Test `PASS`, hoàn thành Tuần 8.

### Tuần 9: Xây dựng bộ dữ liệu bán mô phỏng (`OpenPit_Realistic_v1`)
- [x] **Ngày 1:** Tạo nhánh `tuan_9`, dựng cấu trúc `data/02_realistic_openpit/OpenPit_Realistic_v1/`, đưa DEM thực tế Hà Tu (`EPSG:32648`) vào dự án QGIS, chốt thiết kế 8 lớp (gồm cả lớp 2.5D `survey_points` — `PointZ`) trong `DATA_DICTIONARY_REALISTIC.md` và lập bảng nguồn gốc `provenance.csv`.
- [x] **Ngày 2:** Số hóa 5 lớp Polygon bám địa hình DEM Hà Tu (`EPSG:32648`): `mine_boundary`, `pit_boundary`, `benches`, `waste_dumps` (trong `openpit_realistic_layers.gpkg`) và `stockpiles.shp`; kiểm tra bằng `VectorQualityChecker` đạt 5/5 lớp `PASS`.
- [x] **Ngày 3:** Số hóa lớp đường vận tải `haul_roads` (`LineString`) trên QGIS và tạo tự động `blast_holes.geojson` (`Point`) cùng lớp 2.5D `survey_points` (`PointZ`, `has_z: true`) trích cao độ thực từ DEM Hà Tu; kiểm tra 8/8 lớp Vector đạt `PASS` và đồng nhất `EPSG:32648`.
- [x] **Ngày 4:** Kiểm tra sạch cấu trúc đa định dạng (`.gpkg`, `.shp`, `.geojson`, `.tif`) của `OpenPit_Realistic_v1`, đối chiếu độc lập bằng `ogrinfo`/`gdalinfo` và lập bảng đáp án chuẩn `data/02_realistic_openpit/docs/ground_truth_realistic.md` cho đủ 9 lớp (khớp AOI trên nền DEM Hà Tu).
- [x] **Ngày 5:** Chạy kiểm thử tích hợp CLI trên bộ `OpenPit_Realistic_v1` (4/4 định dạng, 9/9 bản ghi: 8 Vector `PASS` + 1 DEM thực `PASS (INFO)`, 0 lỗi, xác nhận `has_z: true` cho `survey_points`), đối chiếu khớp `ground_truth_realistic.md`, xuất báo cáo JSON/HTML và giữ nguyên 41/41 Unit Test `PASS`, hoàn thành Tuần 9.

### Tuần 10: Kiểm thử Tích hợp & Đánh giá Hiệu năng (Benchmark)
- [x] **Ngày 1:** Tạo nhánh `tuan_10`, cấu hình `.gitignore` cho `benchmark_workspace/`, thu thập tự động thông số phần cứng/GDAL (`environment_info.json`) và chốt kịch bản đo 3 mức tải (10 – 100 – 500 tệp × 3 lần lặp) trong `BENCHMARK_PLAN.md`.
- [x] **Ngày 2:** Viết script `tests/generate_benchmark_datasets.py` tự động sinh 3 tập tải Benchmark (`batch_10`, `batch_100`, `batch_500`) đủ 4 định dạng kèm 5–10% tệp lỗi trong `benchmark_workspace/`, xuất `benchmark_manifest.json` và kiểm tra thông suốt bằng CLI trên `batch_10`.
- [x] **Ngày 3:** Viết script `tests/run_benchmark.py` đo hiệu năng tự động 3 lần/mức tải (`batch_10`, `batch_100`, `batch_500` và `real_dem_single`), ghi nhận thời gian (min/trung vị/max), thông lượng, Peak RAM và Crash Isolation 100%, xuất `benchmark_raw.json`, `benchmark_results.csv` và `benchmark_results.md`.
- [x] **Ngày 4:** Chạy kiểm thử tương thích Tầng 3 trên bộ dữ liệu công khai độc lập (`data/ha_tu_gis_pilot_v1/data/03_public/`), xuất báo cáo `public_t3_batch.json`/`public_t3_report.html`, lập bảng Compatibility (`public_compatibility_report.md` — 9/9 bản ghi `PASS` qua 3 hệ tọa độ) và giữ nguyên 41/41 Unit Test `PASS`.
- [x] **Ngày 5:** Tổng hợp toàn bộ số liệu Benchmark (10–100–500 tệp), kết quả tương thích Tầng 3 (`03_public`) và đối chiếu tiêu chí nghiệm thu Giai đoạn 3 vào `data/05_benchmark_results/WEEK10_EVALUATION_SUMMARY.md`, giữ nguyên 41/41 Unit Test `PASS`, hoàn thành Tuần 10 và Giai đoạn 3.

---

## GIAI ĐOẠN 4: ĐÓNG GÓI & BÁO CÁO (TUẦN 11 – TUẦN 12)

### Tuần 11: Đối chiếu chéo độc lập (QGIS/GDAL) & Đóng băng mã nguồn (Code Freeze)
- [x] **Ngày 1:** Tạo nhánh `tuan_11`, dựng thư mục `data/06_crosscheck_results/raw_logs/`, kiểm tra phiên bản `gdalinfo`/`ogrinfo`, chốt kịch bản đối chiếu chéo 10 mẫu đại diện (`V1–V6`, `R1–R4`) cùng ngưỡng dung sai trong `CROSSCHECK_PLAN.md`.
- [x] **Ngày 2:** Viết script `tests/crosscheck_vector.py` đối chiếu chéo tự động 6 tệp / 15 lớp Vector (`V1–V6`) giữa JSON công cụ và `ogrinfo -al -so`, lưu log gốc vào `raw_logs/`, xuất `vector_crosscheck.csv` và `vector_crosscheck_report.md` kèm ảnh đối chiếu QGIS cho lớp 2.5D `survey_points`.
- [x] **Ngày 3:** Bổ sung `statistics.data_type` đồng bộ schema/extractor, viết script `tests/crosscheck_raster.py` đối chiếu chéo tự động 4 tệp Raster (`R1–R4`) với `gdalinfo -json -stats` (`GDAL_PAM_ENABLED=NO`), đạt **28/28 (100.00%)**, lưu log gốc vào `raw_logs/`, xuất `raster_crosscheck.csv`, `raster_crosscheck_report.md` kèm ảnh đối chiếu QGIS.
- [x] **Ngày 4:** Rà soát và dọn sạch mã nguồn (`src/`), kiểm tra `cli.py --help`, xuất cấu hình môi trường tái lập (`environment.yml`), hoàn thiện `README.md` hướng dẫn cài đặt & sử dụng CLI, giữ nguyên 41/41 Unit Test `PASS`.
- [x] **Ngày 5:** Tổng hợp báo cáo độ chính xác đối chiếu chéo (`data/06_crosscheck_results/WEEK11_CROSSCHECK_SUMMARY.md`), chạy kiểm chứng toàn diện lần cuối (41/41 Unit Test `PASS`, đối chiếu Vector/Raster khớp 100%), hợp nhất về nhánh `main` và gắn thẻ đóng băng mã nguồn (`v1.0.0`), hoàn thành Tuần 11.

### Tuần 12: Viết luận văn & Chuẩn bị Demo bảo vệ
- [ ] **Ngày 1:** Hoàn thiện dàn ý chi tiết và viết Chương 1 (Mở đầu) & Chương 2 (Cơ sở lý thuyết & Khảo sát dữ liệu GIS mỏ lộ thiên).
- [ ] **Ngày 2:** Viết Chương 3 (Thiết kế hệ thống, JSON Schema 6 khối, bộ luật QA) & Chương 4 (Triển khai các module Core Pipeline).
- [ ] **Ngày 3:** Viết Chương 5 (Kiểm thử 3 tầng, Error Cases, Benchmark 10–500 tệp, Đối chiếu chéo QGIS/GDAL) & Kết luận – Hướng phát triển.
- [ ] **Ngày 4:** Rà soát định dạng quyển luận văn, thiết kế Slide bảo vệ và đóng gói kịch bản Demo (1 bộ chuẩn + 1 bộ lỗi + 1 bộ công khai).
- [ ] **Ngày 5:** Chạy thử toàn bộ kịch bản Demo trực tiếp không crash, rà soát câu hỏi phản biện và hoàn tất bàn giao Đồ án Tốt nghiệp.