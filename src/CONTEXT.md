# Context mã nguồn

Đối chiếu ngày 2026-12-21, sau tổ chức lại code trên nhánh `review/reorganize-code`. Danh sách module/symbol: [CODE_INDEX.md](../docs/CODE_INDEX.md).

## Vị trí implementation

- `extractors/vector.py`, `extractors/raster.py`: đọc metadata; `quality/vector.py`, `quality/raster.py`: QA; `reports/html.py`: báo cáo.
- Vector QA: `_layer_rules` lấy cấu hình, `_scan_features` duyệt một lượt, `_geometry_checks` xử lý RV03, `_evaluate_layer` tổng hợp. Raster QA: `check` quản lý mở/đóng tệp, `_evaluate_dataset` ghép `_check_spatial`, `_check_resolution`, `_check_band`; `_pixel_stats` thống kê từng cửa sổ, `_pixel_checks` phát luật một lần cho toàn ảnh. `_check_pixels` giữ helper nhận mảng cũ.
- `constants.py`: schema version và phần mở rộng; class giữ set riêng và quyền override cũ.
- `records.py`: factory record/quality/lỗi độc lập; `spatial.py`: CRS và affine dùng chung.
- `batch_processor.py`, `normalizer.py`, `cli.py`: điều phối và giao diện. `__main__.py` cho phép `python -m src`; `python src/cli.py` vẫn hoạt động.
- `vector_extractor.py`, `raster_extractor.py`, `vector_quality_checker.py`, `raster_quality_checker.py`, `html_report_generator.py` ở gốc là adapter cho import/demo cũ, không chứa implementation riêng.
- Các `__init__.py` không import sẵn GDAL hay module con; tìm và sửa logic tại đúng package thay vì adapter.

## Hợp đồng pipeline

1. `cli.main(argv)` nhận `--input`, `--output`, `--html`, `--provenance`. Thành công vận hành trả `0`, lỗi đường dẫn/ghi báo cáo trả `1`; có lỗi QA trong dữ liệu vẫn có thể trả `0`.
2. `BatchMetadataProcessor.run()` điều phối `_iter_files` → `_process_file` → `_extract_records`, duyệt đệ quy, bỏ sidecar, phân tuyến theo phần mở rộng. File không hỗ trợ được ghi trong `batch_summary.unsupported_files`, không tạo dataset B02.
3. `VectorMetadataExtractor.extract()` trả danh sách record theo layer; `RasterMetadataExtractor.extract()` trả một record. Lỗi đọc được biểu diễn trong `quality.checks`.
4. Batch gọi QA nếu record đầu vector / record raster chưa có `ERROR`. `apply_to_records` ghép theo layer; `apply_to_record` thay khối quality.
5. `MetadataNormalizer.normalize(record, data_type)` deepcopy, đổi tên format/unit/geometry, chuẩn đường dẫn `/`, thêm `identification.data_type`, lọc số không hữu hạn ở extent và một số thống kê.
6. `save_to_json()` của batch dùng `allow_nan=False`. HTML đọc cùng dict hoặc JSON từ đĩa, escape nội dung qua `_escape`.

## Dạng dữ liệu và cách đếm

- Lỗi batch giữ ngoại lệ API cũ: không có `statistics.data_type`; lỗi extractor có khóa này. Không tự đồng nhất schema khi refactor.
- Record: `schema_version="1.0"` + 6 khối. Xem [template](../metadata_schema_template.json); template mô tả record thô; normalizer thêm `identification.data_type`. [Hợp đồng JSON](../docs/SCHEMA.md) mô tả riêng record chuẩn hóa và lỗi batch cũ.
- Batch: `schema_version`, `batch_summary`, `datasets`. `total_files_scanned` chỉ đếm file có phần mở rộng được hỗ trợ, kể cả file hỏng.
- `total_records = vector_records + raster_records + error_records`; hai bộ đếm vector/raster loại record có `ERROR`, nhưng giữ record có `WARNING`/`INFO`.
- Vector thô giữ tên driver/geometry OGR; normalizer đổi `GPKG→GeoPackage`, `GTiff→GeoTIFF`, `metre→meters`, `Line String→LineString`.
- Raster dùng min/max chính xác band 1, resolution lấy độ dài vector pixel affine và làm tròn 4 chữ số. QA quét band 1 theo cửa sổ tối đa 512×512, giữ số đếm NoData và cực trị toàn ảnh. Mảng NumPy được giới hạn theo cửa sổ; cache/driver GDAL vẫn có thể dùng thêm RAM, code không thay cấu hình cache toàn tiến trình.
- `nodata_ratio` nằm ở kết quả checker riêng, không được đưa vào record batch bởi `apply_to_record`.
- Provenance mặc định: vector `SYNTHETIC`, raster `PUBLIC_ORIGINAL`. `--provenance` ghi đè cho toàn lô; CLI chưa đọc `provenance.csv` hay nhận `source_url`.

## Quy tắc QA hiện tại

| Mã | Ý nghĩa / mức trong checker |
| --- | --- |
| B01 / B02 | Không đọc được: ERROR; sai định dạng: UNSUPPORTED |
| R01 | Thiếu CRS: WARNING |
| RV01 / RV02 | Geometry rỗng / không hợp lệ: ERROR |
| RV03 | Trộn geometry hoặc khác kỳ vọng: WARNING |
| RV04 / RV05 | Thiếu cột bắt buộc/ID hoặc ô NULL/chuỗi trắng / trùng ID: ERROR |
| RV06 | Thiếu `.shx`/`.dbf`: ERROR; thiếu `.prj`: WARNING |
| RR01 / RR02 | Thiếu georeference: ERROR; resolution bất thường: WARNING |
| RR03 | NoData: 100% ERROR, từ 90% WARNING, trên 0% INFO |
| RR04 | Min=max trên pixel hợp lệ: WARNING |

- Mặc định vector chỉ có cấu hình nghiệp vụ cho `haul_roads` (`road_id`, `status`) và `blast_holes` (`hole_id`); API cho phép truyền cột/ID/geometry kỳ vọng, CLI chưa có cờ tương ứng.
- Raster: `max_aspect_ratio=2.0`, `nodata_warning_threshold=90.0`; INFO không làm checker FAIL.
- HTML ưu tiên `ERROR > WARNING/UNSUPPORTED > INFO > PASS`; vector checker hiện FAIL khi có bất kỳ check.

## Điểm cần tra trước khi sửa

[Review](../docs/CODE_REVIEW.md) lưu 7 lỗi đã sửa (H005). Thiếu GeoTransform độc lập CRS; chỉ hỗ trợ vị trí affine, chưa suy ra extent từ GCP/RPC. `spatial.py` dùng chung bbox bốn góc và độ dài pixel cho raster. Vector ghép lỗi cấp tệp tới mọi layer. NoData so ngưỡng trước khi làm tròn. Khi đổi schema/rule, đối chiếu extractor, checker, normalizer, HTML, test và evaluator.
