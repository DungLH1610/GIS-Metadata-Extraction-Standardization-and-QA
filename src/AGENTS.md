# Làm việc với mã nguồn

- Đọc [CONTEXT.md](CONTEXT.md) rồi mở đúng module trong [chỉ mục](../docs/CODE_INDEX.md).
- Implementation ở `extractors/`, `quality/`, `reports/`; sửa tại đó. Năm module tên cũ ở gốc `src/` chỉ phục vụ tương thích, không nhân bản logic vào chúng.
- Giữ toàn bộ CLI/tham số/interface cũ theo `../AGENTS.md`; cập nhật `../HISTORY.md` cho mỗi đợt sửa và kiểm chứng.
- Giữ hợp đồng khác nhau: vector trả `list[dict]`, raster trả `dict`; normalizer thêm `identification.data_type`.
- Không đồng nhất số tệp, số layer và số bản ghi; không đổi cách đếm `error_records` mà thiếu kiểm thử tương ứng.
- Giữ metadata thiếu dưới dạng `None`, giữ schema của bản ghi lỗi và cô lập lỗi từng tệp.
- Phân biệt metadata thô với metadata sau chuẩn hóa; template JSON là mẫu cấu trúc; [JSON Schema](../docs/SCHEMA.md) chỉ kiểm chứng khi phát triển, không thêm validation vào CLI.
- Kiểm tra mã luật, severity, bước gắn QA và báo cáo HTML khi thay QA. Các sai lệch đã biết nằm trong [review](../docs/CODE_REVIEW.md).
- Không tự suy diễn provenance từ tên file; kiểm tra nhãn mặc định và `--provenance` khi sửa luồng dữ liệu.
- Giữ việc escape dữ liệu trước khi chèn vào HTML; báo cáo phải dùng được offline.
- Khi sửa đọc GIS, giữ vòng đời datasource/layer/band hợp lệ, giải phóng tài nguyên và không sửa dữ liệu đầu vào.
- Cặp test tương ứng nằm trong [tests/CONTEXT.md](../tests/CONTEXT.md). Thêm ca hồi quy cho lỗi logic được sửa.
