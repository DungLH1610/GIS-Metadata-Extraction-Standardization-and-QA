# Context dữ liệu và bằng chứng

Kiểm kê ngày 2026-12-21. Mở đúng nhóm dưới đây; không cần đọc mọi JSON/HTML để hiểu dự án.

| Nhóm | Vai trò | Đọc trước |
| --- | --- | --- |
| `02_realistic_openpit/OpenPit_Realistic_v1/` | Vector bán mô phỏng + DEM Hà Tu, đủ 4 format | [dictionary](02_realistic_openpit/docs/DATA_DICTIONARY_REALISTIC.md), [ground truth](02_realistic_openpit/docs/ground_truth_realistic.md) |
| `02_realistic_openpit/docs/` | Nguồn gốc, QGIS project/ảnh, JSON/HTML đã sinh | [provenance.csv](02_realistic_openpit/docs/provenance.csv) |
| `03_error_cases/` | 21 ca: vector/raster/system, gồm ca sạch và lỗi cố ý | [plan](04_expected_results/ERROR_CASES_PLAN.md), [CSV đáp án](04_expected_results/expected_qa_findings.csv) |
| `04_expected_results/` | Đáp án + snapshot chấm 21 ca | [qa_evaluation_summary.md](04_expected_results/qa_evaluation_summary.md) |
| `05_benchmark_results/` | Benchmark 10/100/500, môi trường cũ, báo cáo tương thích | [WEEK10_EVALUATION_SUMMARY.md](05_benchmark_results/WEEK10_EVALUATION_SUMMARY.md) |
| `06_crosscheck_results/` | Đối chiếu ogrinfo/gdalinfo, tool JSON, raw log | [WEEK11_CROSSCHECK_SUMMARY.md](06_crosscheck_results/WEEK11_CROSSCHECK_SUMMARY.md) |

## Nguồn nằm ngoài `data/`

- `tests/test_data/`: baseline extractor, có DEM lớn và các vector; [ground_truth.md](../ground_truth.md) ở gốc là tài liệu đối chiếu lịch sử.
- `tests/batch_test_data/`: hỗn hợp nhiều format, file hỏng, file không hỗ trợ và sidecar.
- `tests/qa_vector_data/`, `tests/qa_raster_data/`: fixture QA nhỏ. Xem [scripts/CONTEXT.md](../scripts/CONTEXT.md) để biết script tạo lại và tác động ghi đè.
- `tests/expected/`, `tests/output/`: đáp án tham khảo / đầu ra đã lưu; không đồng nghĩa đã kiểm thử với code hiện tại.
- `tuan_1/`, `tuan_2/`: tài liệu và mẫu GIS theo tuần, bao gồm QGIS sample data. Không phải mã thực thi; chỉ mở khi cần truy nguồn hoặc lịch sử. Schema chính đang dùng ở gốc, `tuan_2/metadata_schema_template.json` là bản lịch sử.

## Giới hạn và sai lệch đã thấy

- `data/ha_tu_gis_pilot_v1/` **không tồn tại trong checkout**, dù README cũ và các báo cáo có dẫn tới dữ liệu Tầng 3. Báo cáo đã lưu không thay thế dữ liệu nguồn.
- `provenance.csv` ghi DEM là `raster/dem_ha_tu.tif`, trong khi file hiện có là `raster/mo_ha_tu.tiff`; cần xác nhận tương ứng trước khi dùng manifest để tự động ánh xạ.
- Pipeline chưa nạp provenance theo manifest: mặc định vector SYNTHETIC, raster PUBLIC_ORIGINAL; `--provenance` áp dụng cả lô. Không dùng một nhãn chung để mô tả chính xác lô có nhiều nguồn khác nhau.
- `environment_info.json` lưu Python 3.11.18/GDAL 3.12.4; lần review dùng runtime khác, ghi tại [tests/CONTEXT.md](../tests/CONTEXT.md).
- Đợt tiếp theo đã chạy benchmark riêng và crosscheck trên các mẫu hiện có; xem [VALIDATION.md](../docs/VALIDATION.md). Không ghi đè bằng chứng cũ, không tái lập nguồn Tầng 3.

H025: đã tìm thấy hai gói nguồn tại thư mục cùng cấp repository: `../ha_tu_gis_pilot_v1/` và `../gis_mo_than_viet_nam_v2/`; SHA-256 của 53 tệp nguồn nghiệm thu khớp. Đường dẫn trong data vẫn thiếu. Nguồn GIS không đưa vào commit; clone cần được cấp riêng. Xem [bằng chứng nghiệm thu](../docs/validation/acceptance_20261221/README.md); đây không phải chạy lại toàn bộ crosscheck H016.
