# Chỉ mục code theo tác vụ

Cập nhật 2026-12-21 sau tổ chức lại code. Giữ ID cũ, bổ sung C09–C11 và T13–T20; vị trí mới dưới đây. Tìm theo symbol thay vì phụ thuộc số dòng dễ thay đổi.

## Điểm vào context

| Cần biết | Tài liệu |
| --- | --- |
| Cài công cụ/môi trường và kiểm tra chung | [DEVELOPMENT.md](DEVELOPMENT.md), [pyproject.toml](../pyproject.toml), [requirements-dev.txt](../requirements-dev.txt), [environment.yml](../environment.yml), [lockfile Windows](../environment.win-64.lock), [runtime.json](../runtime.json) |
| Quy ước agent / trạng thái ngắn | [AGENTS.md](../AGENTS.md), [CONTEXT.md](../CONTEXT.md) |
| Pipeline, schema, QA | [src/CONTEXT.md](../src/CONTEXT.md) |
| Test, runtime, script đánh giá | [tests/CONTEXT.md](../tests/CONTEXT.md) |
| Công cụ sinh dữ liệu, chấm điểm, đo hiệu năng | [scripts/CONTEXT.md](../scripts/CONTEXT.md) |
| Nguồn GIS, fixture, báo cáo đã lưu | [data/CONTEXT.md](../data/CONTEXT.md) |
| Lỗi đã tái hiện và thứ tự xử lý | [CODE_REVIEW.md](CODE_REVIEW.md) |
| Kiểm chứng benchmark/crosscheck mới | [VALIDATION.md](VALIDATION.md), [số đo H016](validation/2026-12-21.json), [số đo H020](validation/2026-12-21-measurement.json) |
| RAM raster trước/sau đọc theo cửa sổ | [42 lượt đo H021–H022](validation/2026-12-21-raster-memory.json), test T20 |
| Tái tạo lockfile / rà cuối nhánh với main | [Lockfile H023](validation/2026-12-21-lock.json), [review H024](validation/2026-12-21-review.json), [thứ tự review commit](REORGANIZATION.md) |
| Requirements, nghiệm thu và UML | [context tài liệu](CONTEXT.md), [REQUIREMENTS.md](REQUIREMENTS.md), [TEST_EXECUTION_REPORT.md](TEST_EXECUTION_REPORT.md), [UML_GUIDE.md](UML_GUIDE.md) |
| Cấu trúc mới và cách review nhánh | [REORGANIZATION.md](REORGANIZATION.md) |

## C01–C08: mã nguồn lõi

| ID | File / symbol chính | Đọc khi cần | Test |
| --- | --- | --- | --- |
| C01 | [cli.py](../src/cli.py): `build_parser`, `main` | Tham số CLI, exit code, JSON + HTML | T03, T05 |
| C02 | [batch_processor.py](../src/batch_processor.py): `BatchMetadataProcessor.run`, `save_to_json` | Duyệt thư mục, phân tuyến, sidecar, ghép QA, đếm record | T03 |
| C03 | [extractors/vector.py](../src/extractors/vector.py): `VectorMetadataExtractor.extract`, `_extract_layer` | GPKG/SHP/GeoJSON, CRS, fields, extent, Z | T01 |
| C04 | [extractors/raster.py](../src/extractors/raster.py): `RasterMetadataExtractor.extract` | GeoTIFF, GeoTransform, band 1, min/max | T02 |
| C05 | [quality/vector.py](../src/quality/vector.py): `VectorQualityChecker.check`, `_evaluate_layer`, `apply_to_records` | R01/RV01–RV06, cột bắt buộc, ID, ghép theo layer | T04 |
| C06 | [quality/raster.py](../src/quality/raster.py): `RasterQualityChecker.check`, `apply_to_record` | R01/RR01–RR04, NoData, resolution, đọc theo cửa sổ | T05, T20 |
| C07 | [normalizer.py](../src/normalizer.py): `MetadataNormalizer.normalize` | Format/unit/geometry, đường dẫn, NaN/Inf, data_type | T03 |
| C08 | [reports/html.py](../src/reports/html.py): `HtmlReportGenerator.generate_html`, `save_html`, `generate_from_json_file` | HTML offline, badge, escape | T05 |

Các package có `__init__.py` nhẹ, không nạp trước module con: [src](../src/__init__.py), [extractors](../src/extractors/__init__.py), [quality](../src/quality/__init__.py), [reports](../src/reports/__init__.py). [src/__main__.py](../src/__main__.py) là entrypoint `python -m src`.

Các module tương thích chỉ re-export class và chuyển tiếp demo cũ: [vector_extractor.py](../src/vector_extractor.py), [raster_extractor.py](../src/raster_extractor.py), [vector_quality_checker.py](../src/vector_quality_checker.py), [raster_quality_checker.py](../src/raster_quality_checker.py), [html_report_generator.py](../src/html_report_generator.py). Sửa implementation ở bảng C01–C08.

C09: [spatial.py](../src/spatial.py), `crs_details`/`pixel_size`/`raster_bounds`: affine raster dùng chung; test T14.

C10: [records.py](../src/records.py), `build_record`/`error_record`/`quality_block`: schema dùng chung; test T15.

C11: [constants.py](../src/constants.py), schema version/phần mở rộng dùng chung; class giữ set độc lập và override cũ; test T15.

C05 tách `_layer_rules` → `_scan_features` (một lượt) → `_geometry_checks`/`_evaluate_layer`. C06 tách `_check_spatial`, `_check_resolution`, `_check_band` dưới `_evaluate_dataset`; `_pixel_stats` gom số đếm/cực trị từng cửa sổ, `_pixel_checks` phát luật toàn ảnh, `_check_pixels` giữ helper cũ; `check` giữ ranh giới ngoại lệ và vòng đời datasource.

## T01–T20: test và công cụ thực nghiệm

| ID | File | Mục đích |
| --- | --- | --- |
| T01 | [test_vector_extractor.py](../tests/test_vector_extractor.py) | 5 test vector metadata |
| T02 | [test_raster_extractor.py](../tests/test_raster_extractor.py) | 6 test raster metadata |
| T03 | [test_batch_processor.py](../tests/test_batch_processor.py) | 7 test normalizer/batch/CLI |
| T04 | [test_vector_quality_checker.py](../tests/test_vector_quality_checker.py) | 10 test vector QA |
| T05 | [test_raster_quality_and_report.py](../tests/test_raster_quality_and_report.py) | 13 test raster QA/HTML/CLI |
| T20 | [test_raster_windows.py](../tests/test_raster_windows.py) | 6 test QA raster theo cửa sổ, biên ảnh, ngưỡng toàn ảnh, lỗi đọc và layout GeoTIFF |
| T19 | [test_measurement.py](../tests/test_measurement.py) | 10 test crosscheck affine, độ phủ benchmark và worker cũ/mới |
| T18 | [test_schema.py](../tests/test_schema.py), [SCHEMA.md](SCHEMA.md) | 6 test schema, ba dạng record và batch; schema tại [metadata](../schemas/metadata.schema.json), [batch](../schemas/batch.schema.json) |
| T17 | [scripts/check.py](../scripts/check.py), [test_checks.py](../tests/test_checks.py) | Cổng môi trường/lint/test và 3 test runner |
| T16 | [test_generators.py](../tests/test_generators.py) | 3 test import/CLI/helper generator cũ và mới |
| T15 | [test_pipeline_contract.py](../tests/test_pipeline_contract.py) | 4 test hợp đồng record, cô lập lỗi giữa layer và tùy chỉnh hằng class |
| T14 | [test_regressions.py](../tests/test_regressions.py) | 10 test CR-01–CR-07 |
| T13 | [test_entrypoints.py](../tests/test_entrypoints.py) | 7 test tương thích import/CLI/benchmark worker/evaluator |
| T06 | [create_qa_vector_samples.py](../scripts/create_qa_vector_samples.py), [create_qa_raster_samples.py](../scripts/create_qa_raster_samples.py) | Sinh fixture QA qua `main()`; import không ghi dữ liệu |
| T07 | [create_error_cases_vector.py](../scripts/create_error_cases_vector.py), [create_error_cases_raster_and_system.py](../scripts/create_error_cases_raster_and_system.py) | Sinh 21 ca lỗi |
| T08 | [create_realistic_points.py](../scripts/create_realistic_points.py) | Sinh điểm theo DEM/bộ realistic |
| T09 | [evaluate_error_cases.py](../scripts/evaluate_error_cases.py): `evaluate` | Chấm JSON đã có với CSV đáp án |
| T10 | [generate_benchmark_datasets.py](../scripts/generate_benchmark_datasets.py), [run_benchmark.py](../scripts/run_benchmark.py), [capture_env_info.py](../scripts/capture_env_info.py) | Sinh lô / đo 3 lượt / ghi môi trường |
| T11 | [crosscheck_vector.py](../scripts/crosscheck_vector.py), [crosscheck_raster.py](../scripts/crosscheck_raster.py) | Đối chiếu với ogrinfo/gdalinfo |
| T12 | [generate_compatibility_table.py](../scripts/generate_compatibility_table.py) | Tổng hợp tương thích từ JSON Tầng 3 đã lưu |

Các script T06–T12 có adapter cùng tên trong `tests/` cho 12 lệnh cũ; loader chung tại [scripts/_compat.py](../scripts/_compat.py), package tại [scripts/__init__.py](../scripts/__init__.py). Lịch sử mọi đợt sửa: [HISTORY.md](../HISTORY.md).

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
rg --files src tests scripts -g "*.py"
rg -n "def apply_to_records|qa_by_layer" src/quality/vector.py
rg -n "RR03|nodata_ratio" src/quality/raster.py tests/test_raster_quality_and_report.py
```

Không cần nạp `tuan_1/sample_data/`, báo cáo HTML/JSON hay toàn bộ nhật ký để sửa một module. Nếu đổi symbol, thêm module hoặc đổi đường dẫn fixture, cập nhật đúng hàng tương ứng ở đây.
