# Chỉ mục code theo tác vụ

Cập nhật 2026-12-21. ID dùng để tra cứu, không đổi tên hay đánh lại số file nguồn. Tìm theo symbol thay vì phụ thuộc số dòng dễ thay đổi.

## Điểm vào context

| Cần biết | Tài liệu |
| --- | --- |
| Quy ước agent / trạng thái ngắn | [AGENTS.md](../AGENTS.md), [CONTEXT.md](../CONTEXT.md) |
| Pipeline, schema, QA | [src/CONTEXT.md](../src/CONTEXT.md) |
| Test, runtime, script đánh giá | [tests/CONTEXT.md](../tests/CONTEXT.md) |
| Nguồn GIS, fixture, báo cáo đã lưu | [data/CONTEXT.md](../data/CONTEXT.md) |
| Lỗi đã tái hiện và thứ tự xử lý | [CODE_REVIEW.md](CODE_REVIEW.md) |

## C01–C08: mã nguồn lõi

| ID | File / symbol chính | Đọc khi cần | Test |
| --- | --- | --- | --- |
| C01 | [cli.py](../src/cli.py): `build_parser`, `main` | Tham số CLI, exit code, JSON + HTML | T03, T05 |
| C02 | [batch_processor.py](../src/batch_processor.py): `BatchMetadataProcessor.run`, `save_to_json` | Duyệt thư mục, phân tuyến, sidecar, ghép QA, đếm record | T03 |
| C03 | [vector_extractor.py](../src/vector_extractor.py): `VectorMetadataExtractor.extract`, `_extract_layer` | GPKG/SHP/GeoJSON, CRS, fields, extent, Z | T01 |
| C04 | [raster_extractor.py](../src/raster_extractor.py): `RasterMetadataExtractor.extract` | GeoTIFF, GeoTransform, band 1, min/max | T02 |
| C05 | [vector_quality_checker.py](../src/vector_quality_checker.py): `VectorQualityChecker.check`, `_evaluate_layer`, `apply_to_records` | R01/RV01–RV06, cột bắt buộc, ID, ghép theo layer | T04 |
| C06 | [raster_quality_checker.py](../src/raster_quality_checker.py): `RasterQualityChecker.check`, `apply_to_record` | R01/RR01–RR04, NoData, resolution | T05 |
| C07 | [normalizer.py](../src/normalizer.py): `MetadataNormalizer.normalize` | Format/unit/geometry, đường dẫn, NaN/Inf, data_type | T03 |
| C08 | [html_report_generator.py](../src/html_report_generator.py): `HtmlReportGenerator.generate_html`, `save_html`, `generate_from_json_file` | HTML offline, badge, escape | T05 |

## T01–T12: test và công cụ thực nghiệm

| ID | File | Mục đích |
| --- | --- | --- |
| T01 | [test_vector_extractor.py](../tests/test_vector_extractor.py) | 5 test vector metadata |
| T02 | [test_raster_extractor.py](../tests/test_raster_extractor.py) | 6 test raster metadata |
| T03 | [test_batch_processor.py](../tests/test_batch_processor.py) | 7 test normalizer/batch/CLI |
| T04 | [test_vector_quality_checker.py](../tests/test_vector_quality_checker.py) | 10 test vector QA |
| T05 | [test_raster_quality_and_report.py](../tests/test_raster_quality_and_report.py) | 13 test raster QA/HTML/CLI |
| T06 | [create_qa_vector_samples.py](../tests/create_qa_vector_samples.py), [create_qa_raster_samples.py](../tests/create_qa_raster_samples.py) | Sinh fixture QA, có ghi dữ liệu khi import |
| T07 | [create_error_cases_vector.py](../tests/create_error_cases_vector.py), [create_error_cases_raster_and_system.py](../tests/create_error_cases_raster_and_system.py) | Sinh 21 ca lỗi |
| T08 | [create_realistic_points.py](../tests/create_realistic_points.py) | Sinh điểm theo DEM/bộ realistic |
| T09 | [evaluate_error_cases.py](../tests/evaluate_error_cases.py): `evaluate` | Chấm JSON đã có với CSV đáp án |
| T10 | [generate_benchmark_datasets.py](../tests/generate_benchmark_datasets.py), [run_benchmark.py](../tests/run_benchmark.py), [capture_env_info.py](../tests/capture_env_info.py) | Sinh lô / đo 3 lượt / ghi môi trường |
| T11 | [crosscheck_vector.py](../tests/crosscheck_vector.py), [crosscheck_raster.py](../tests/crosscheck_raster.py) | Đối chiếu với ogrinfo/gdalinfo |
| T12 | [generate_compatibility_table.py](../tests/generate_compatibility_table.py) | Tổng hợp tương thích từ JSON Tầng 3 đã lưu |

## Tài liệu nghiệp vụ: chỉ đọc khi tác vụ cần

| Nội dung | Nguồn |
| --- | --- |
| Cách sử dụng | [README.md](../README.md) |
| Phạm vi bắt buộc / ngoài phạm vi | [dac_ta_va_pham_vi.md](../dac_ta_va_pham_vi.md) |
| Mẫu record | [metadata_schema_template.json](../metadata_schema_template.json) |
| Ground truth baseline | [ground_truth.md](../ground_truth.md) |
| Tiến độ thực hiện | [nhat_ky_cong_viec.md](../nhat_ky_cong_viec.md); [bao_cao_tien_do.md](../bao_cao_tien_do.md) là tài liệu tiến độ khác, có nội dung cũ |
| Kế hoạch | [12 tuần](../ke_hoach_chi_tiet_12_tuan.md), [14 tuần](../ke_hoach_14_tuan_metadata_GIS_mo_lo_thien.md); không coi kế hoạch là bằng chứng tính năng đã hoàn thành |

## Tra cứu nhỏ trước, mở rộng sau

```powershell
rg --files src tests -g "*.py"
rg -n "def apply_to_records|qa_by_layer" src/vector_quality_checker.py
rg -n "RR03|nodata_ratio" src/raster_quality_checker.py tests/test_raster_quality_and_report.py
```

Không cần nạp `tuan_1/sample_data/`, báo cáo HTML/JSON hay toàn bộ nhật ký để sửa một module. Nếu đổi symbol, thêm module hoặc đổi đường dẫn fixture, cập nhật đúng hàng tương ứng ở đây.
