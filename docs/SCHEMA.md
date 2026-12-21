# Hợp đồng JSON 1.0

Tài liệu/schema mô tả đầu ra đầy đủ hiện có; không thêm validation vào CLI hoặc thay đổi dữ liệu khi chạy. `MetadataNormalizer.normalize()` vẫn nhận dict theo API cũ, giữ các trường mở rộng mà caller truyền; không phải mọi dict tùy ý đều là record đầy đủ của công cụ.

## Ba dạng record

| Dạng | identification.data_type | statistics.data_type | Nhận diện |
| --- | --- | --- | --- |
| Thô từ extractor | Không có | Có, string hoặc null | Vector trả list record, raster trả một record |
| Sau normalizer | Có, string | Có, string hoặc null | Giá trị thường vector/raster, mặc định unknown; API vẫn cho chuỗi khác |
| Lỗi bất ngờ từ batch | Có | Không có | layer_name=null, thống kê null, có B01/ERROR |

[metadata.schema.json](../schemas/metadata.schema.json) dùng Draft 2020-12, `oneOf` cho ba dạng và `$defs` dùng chung. Ngoại lệ lỗi batch được giới hạn rõ; record bình thường thiếu `statistics.data_type` không được chấp nhận. Không bổ sung khóa này vào lỗi batch chỉ để làm schema đồng nhất.

[metadata_schema_template.json](../metadata_schema_template.json) tiếp tục là mẫu **record thô**, giữ nguyên để không đổi interface của file cũ. [normalized.example.json](../schemas/normalized.example.json) là kết quả chuẩn hóa mẫu đó với data_type mặc định `unknown`.

## Khối và giá trị

- Có `schema_version="1.0"` và sáu khối: identification, spatial_reference, extent, schema, statistics, quality.
- Giá trị chưa biết giữ `null`; các bộ đếm QA là số nguyên không âm. Thống kê raster đọc band 1. `statistics.data_type` là kiểu pixel, khác loại dữ liệu vector/raster trong identification.
- Tên driver, đơn vị và hình học có thể khác nhau trước/sau normalizer. Không dùng enum format quá hẹp để ép record thô thành record chuẩn hóa.
- `provenance_type`, `source_url` và data_type do caller truyền vẫn giữ phạm vi chuỗi của API; choices của CLI không được áp ngược thành giới hạn mới cho API Python.
- Check có rule_id/status/message; các mức hiện tại là ERROR, WARNING, INFO, UNSUPPORTED. Ràng buộc kiểu/cấu trúc không chứng minh phép đo GIS hoặc QA đúng; việc đó thuộc test nghiệp vụ.
- Schema chỉ mô tả JSON: NaN/Infinity không hợp lệ. Test serialize với `allow_nan=False` trước khi validate đầu ra JSON. Không đổi hành vi serialization cũ của các extractor riêng.
- Schema kiểm tra chặt tên khóa để phát hiện typo/drift trong đầu ra chuẩn. Đây là kiểm tra phát triển, không phải hạn chế mới áp lên dict mở rộng của người gọi normalizer.

## Báo cáo batch

[batch.schema.json](../schemas/batch.schema.json) chỉ nhận record đã chuẩn hóa hoặc lỗi batch, không nhận record thô. `generated_at` giữ chuỗi thời gian local không timezone như CLI hiện tại.

`total_files_scanned` đếm tệp GIS hỗ trợ; `total_records` đếm layer/record, không nhất thiết bằng số tệp. `vector_records`/`raster_records` không chứa record ERROR; unsupported_files được liệt kê riêng. Test pipeline đối chiếu tổng bộ đếm với datasets; JSON Schema không tự biểu diễn được mọi quan hệ tính tổng này.

## Xác minh offline

```powershell
python -B -X utf8 scripts/check.py --stage tests
```

[test_schema.py](../tests/test_schema.py) dùng `Draft202012Validator.check_schema`, registry chứa hai tài liệu có ID `urn:gis:metadata:1.0` và `urn:gis:batch:1.0`; không tải schema từ mạng. Kiểm tra record thật, lỗi extractor/batch, mẫu JSON, đầu ra batch và các biến thể bị hỏng có chủ đích. [Tài liệu jsonschema](https://python-jsonschema.readthedocs.io/en/stable/validate/).
