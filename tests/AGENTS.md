# Làm việc với kiểm thử

- Lệnh, môi trường và ánh xạ test nằm trong [CONTEXT.md](CONTEXT.md).
- Chạy từ gốc repo bằng Python có GDAL/OGR + NumPy; dùng `-B` để không sửa `.pyc` đã được theo dõi.
- Unit test là `test_*.py`. Các script `create_*`, `generate_*`, benchmark/crosscheck là công cụ sinh hoặc ghi dữ liệu, không phải bước test mặc định.
- Không import `create_qa_vector_samples.py` hoặc `create_qa_raster_samples.py` để dò symbol: chúng sinh/ghi đè fixture ngay khi import. Dùng đọc tĩnh/AST.
- Dùng `TemporaryDirectory` cho ca mới. Giữ fixture chuẩn, file lỗi có chủ đích, `expected/` và `output/` trừ khi đang cập nhật baseline.
- Thêm regression test theo hành vi quan sát được khi sửa lỗi; không sửa expected chỉ để đạt PASS.
- Đánh giá 21 ca cần JSON được tạo lại bằng code hiện tại; chạy evaluator trên snapshot cũ không xác minh code mới.
- Khi ghi kết quả, nêu rõ số test chạy/skip/fail, phiên bản runtime và dữ liệu còn thiếu. Không dùng số liệu lịch sử như kết quả vừa chạy.
