# Context mã nguồn

Đối chiếu ngày 2026-12-21, sau tổ chức lại code trên nhánh `review/reorganize-code`. Danh sách module/symbol: [CODE_INDEX.md](../docs/CODE_INDEX.md).

## Vị trí implementation

- `extractors/vector.py`, `extractors/raster.py`: đọc metadata; `quality/vector.py`, `quality/raster.py`: QA; `reports/html.py`: báo cáo.
- `batch_processor.py`, `normalizer.py`, `cli.py`: điều phối và giao diện. `__main__.py` cho phép `python -m src`; `python src/cli.py` vẫn hoạt động.
- `vector_extractor.py`, `raster_extractor.py`, `vector_quality_checker.py`, `raster_quality_checker.py`, `html_report_generator.py` ở gốc là adapter cho import/demo cũ, không chứa implementation riêng.
- Các `__init__.py` không import sẵn GDAL hay module con; tìm và sửa logic tại đúng package thay vì adapter.

## Hợp đồng pipeline

1. `cli.main(argv)` nhận `--input`, `--output`, `--html`, `--provenance`. Thành công vận hành trả `0`, lỗi đường dẫn/ghi báo cáo trả `1`; có lỗi QA trong dữ liệu vẫn có thể trả `0`.
2. `BatchMetadataProcessor.run()` duyệt đệ quy, bỏ sidecar, phân tuyến theo phần mở rộng. File không hỗ trợ được ghi trong `batch_summary.unsupported_files`, không tạo dataset B02.
3. `VectorMetadataExtractor.extract()` trả danh sách record theo layer; `RasterMetadataExtractor.extract()` trả một record. Lỗi đọc được biểu diễn trong `quality.checks`.
4. Batch gọi QA nếu record đầu vector / record raster chưa có `ERROR`. `apply_to_records` ghép theo layer; `apply_to_record` thay khối quality.
5. `MetadataNormalizer.normalize(record, data_type)` deepcopy, đổi tên format/unit/geometry, chuẩn đường dẫn `/`, thêm `identification.data_type`, lọc số không hữu hạn ở extent và một số thống kê.
6. `save_to_json()` của batch dùng `allow_nan=False`. HTML đọc cùng dict hoặc JSON từ đĩa, escape nội dung qua `_escape`.

## Dạng dữ liệu và cách đếm

- Record: `schema_version="1.0"` + 6 khối. Xem [template](../metadata_schema_template.json); batch còn thêm `identification.data_type` chưa có trong template.
- Batch: `schema_version`, `batch_summary`, `datasets`. `total_files_scanned` chỉ đếm file có phần mở rộng được hỗ trợ, kể cả file hỏng.
- `total_records = vector_records + raster_records + error_records`; hai bộ đếm vector/raster loại record có `ERROR`, nhưng giữ record có `WARNING`/`INFO`.
- Vector thô giữ tên driver/geometry OGR; normalizer đổi `GPKG→GeoPackage`, `GTiff→GeoTIFF`, `metre→meters`, `Line String→LineString`.
- Raster dùng min/max chính xác band 1, resolution lấy trị tuyệt đối và làm tròn 4 chữ số. QA đọc cả band bằng NumPy; bộ nhớ tăng theo kích thước ảnh.
- `nodata_ratio` nằm ở kết quả checker riêng, không được đưa vào record batch bởi `apply_to_record`.
- Provenance mặc định: vector `SYNTHETIC`, raster `PUBLIC_ORIGINAL`. `--provenance` ghi đè cho toàn lô; CLI chưa đọc `provenance.csv` hay nhận `source_url`.

## Quy tắc QA hiện tại

| Mã | Ý nghĩa / mức trong checker |
| --- | --- |
| B01 / B02 | Không đọc được: ERROR; sai định dạng: UNSUPPORTED |
| R01 | Thiếu CRS: WARNING |
| RV01 / RV02 | Geometry rỗng / không hợp lệ: ERROR |
| RV03 | Trộn geometry hoặc khác kỳ vọng: WARNING |
| RV04 / RV05 | NULL/chuỗi trắng ở cột bắt buộc / trùng ID: ERROR |
| RV06 | Thiếu `.shx`/`.dbf`: ERROR; thiếu `.prj`: WARNING |
| RR01 / RR02 | Thiếu georeference: ERROR; resolution bất thường: WARNING |
| RR03 | NoData: 100% ERROR, từ 90% WARNING, trên 0% INFO |
| RR04 | Min=max trên pixel hợp lệ: WARNING |

- Mặc định vector chỉ có cấu hình nghiệp vụ cho `haul_roads` (`road_id`, `status`) và `blast_holes` (`hole_id`); API cho phép truyền cột/ID/geometry kỳ vọng, CLI chưa có cờ tương ứng.
- Raster: `max_aspect_ratio=2.0`, `nodata_warning_threshold=90.0`; INFO không làm checker FAIL.
- HTML ưu tiên `ERROR > WARNING/UNSUPPORTED > INFO > PASS`; vector checker hiện FAIL khi có bất kỳ check.

## Điểm cần tra trước khi sửa

[Review](../docs/CODE_REVIEW.md) chứa 7 lỗi còn mở; việc tổ chức package không sửa các lỗi này. Đặc biệt: vector extractor đang dùng `V01` thay vì `R01`, QA lỗi cấp tệp có thể bị bỏ khi ghép layer, và cả hai module raster dùng cùng giả định GeoTransform. Khi đổi schema/rule, đối chiếu extractor, checker, normalizer, HTML, unit test và evaluator tại `scripts/`.
