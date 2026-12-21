# Context dự án

Cập nhật: **2026-12-21**. Nhánh local: `review/reorganize-code`, tách từ `main` tại `a7735d7`. Đã bổ sung tài liệu và tổ chức lại package/script, giữ CLI/interface cũ, sửa 7 lỗi QA đã review; xem [hướng dẫn review thay đổi](docs/REORGANIZATION.md).

## Mục tiêu và luồng chính

Công cụ CLI trích metadata và kiểm tra sơ bộ chất lượng GIS mỏ lộ thiên, hỗ trợ 2D/2.5D. Đầu vào: thư mục chứa GPKG, SHP, GeoJSON, GeoTIFF. Đầu ra: JSON tổng hợp, tùy chọn HTML tĩnh.

`python -m src → cli → BatchMetadataProcessor → extractors → quality → MetadataNormalizer → JSON / reports.html`

- 8 module logic lõi + 3 module dùng chung; 5 module tương thích import cũ; 13 file unit test với 90 test; 13 script hỗ trợ đặt tại `scripts/`.
- Schema `1.0`: `identification`, `spatial_reference`, `extent`, `schema`, `statistics`, `quality` và `schema_version`.
- GPKG có thể sinh nhiều bản ghi, mỗi layer một bản ghi. Raster sinh một bản ghi, thống kê/QA đọc band 1.
- Batch cô lập ngoại lệ từng tệp; chỉ `ERROR` được tính trong `error_records`. `WARNING` vẫn thuộc số bản ghi vector/raster.

## Chọn ngữ cảnh theo việc

| Việc cần làm | Đọc tiếp |
| --- | --- |
| Requirements, nghiệm thu và UML | [docs/CONTEXT.md](docs/CONTEXT.md) |
| Tìm module, class, test tương ứng | [docs/CODE_INDEX.md](docs/CODE_INDEX.md) |
| Sửa trích rút, QA, schema, CLI, HTML | [src/CONTEXT.md](src/CONTEXT.md) |
| Chạy test, tái lập kết quả, kiểm tra môi trường | [tests/CONTEXT.md](tests/CONTEXT.md) |
| Sinh fixture, chấm điểm, benchmark/crosscheck | [scripts/CONTEXT.md](scripts/CONTEXT.md) |
| Tìm fixture, nguồn dữ liệu, báo cáo | [data/CONTEXT.md](data/CONTEXT.md) |
| Tra lỗi đã sửa và giới hạn | [docs/CODE_REVIEW.md](docs/CODE_REVIEW.md) |

## Trạng thái đã kiểm chứng

- **90/90 test PASS, không skip** sau sửa lỗi/refactor, gồm kiểm thử tương thích, hồi quy, pipeline và generator; runtime QGIS: Python **3.12.16**, GDAL **3.13.3**, NumPy **2.5.4**.
- Chạy mới bộ `data/03_error_cases`: **21/21** khớp status + rule; TP=23, FP=0, TN=2, FN=0. Kết quả thử lưu tạm, không ghi đè báo cáo đã lưu.
- **7 phát hiện đã sửa** trong review, gồm mất lỗi QA vector, thiếu GeoTransform, raster xoay, thiếu cột bắt buộc, làm tròn NoData, mã CRS và báo cáo crash isolation.
- Đã có recipe `environment.yml` và runtime QGIS đã kiểm chứng; môi trường Conda từ recipe và prefix mới từ lockfile Windows 64-bit đều đạt 90/90 test; 71/71 gói lock khớp URL/build/checksum (H023, offline từ cache local). Chưa có thư mục `data/ha_tu_gis_pilot_v1/` trong checkout này. H025 xác minh nguồn nghiệm thu tại các thư mục cùng cấp repository; xem docs/CONTEXT.md. Các nguồn này phải được cấp riêng khi clone.
- H020 chạy benchmark tuần tự 4 kịch bản × 3 lượt, độ phủ tệp đo được 100%; raster crosscheck 14/14, vector H016 40/40. [Kiểm chứng mới](docs/VALIDATION.md) ghi giới hạn cache/tiến trình nền; chưa phải thí nghiệm cache được kiểm soát. Môi trường báo cáo lịch sử khác runtime hiện tại.
- H021–H022 giới hạn mảng NumPy QA raster bằng cửa sổ 512×512; 216 ca pixel/66 record không đổi. Phép đo riêng QA trên raster 8192², cache mặc định: peak 953.62→338.53 MiB; cache/driver GDAL vẫn ảnh hưởng RAM tổng. Số đo và giới hạn tại [VALIDATION.md](docs/VALIDATION.md).
- H024 rà nhánh với main: 84 chữ ký cũ/41 thân test gốc giữ nguyên, CLI giữ hợp đồng; 66 record có 15 khác biệt thuộc các sửa QA đã ghi nhận. [Hướng dẫn review](docs/REORGANIZATION.md) có thứ tự commit, bằng chứng và phạm vi từng đợt; chưa merge/push.

Thông tin sử dụng: [README.md](README.md). Phạm vi: [dac_ta_va_pham_vi.md](dac_ta_va_pham_vi.md). Lịch sử thao tác code: [HISTORY.md](HISTORY.md). Nhật ký luận văn: [nhat_ky_cong_viec.md](nhat_ky_cong_viec.md); chỉ đọc khi cần tiến độ/lịch sử.
