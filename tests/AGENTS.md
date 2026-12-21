# Làm việc với kiểm thử

- Lệnh, môi trường và ánh xạ test nằm trong [CONTEXT.md](CONTEXT.md).
- Chạy từ gốc repo bằng Python có GDAL/OGR + NumPy; dùng `-B` để hạn chế bytecode thừa.
- Unit test là `test_*.py`. Công cụ sinh dữ liệu/benchmark/crosscheck ở `scripts/`, không phải bước test mặc định; xem [scripts/CONTEXT.md](../scripts/CONTEXT.md).
- Kiểm tra thay đổi package/CLI bằng `test_entrypoints.py`; import implementation mới trong test nghiệp vụ, giữ test riêng cho API tương thích.
- Các file script không có tiền tố `test_` là adapter cho lệnh cũ, implementation nằm ở `scripts/`; không xóa adapter hay nhân bản logic. Generator chỉ ghi dữ liệu khi gọi CLI/main/builder/helper; test dùng thư mục tạm.
- Dùng `TemporaryDirectory` cho ca mới. Giữ fixture chuẩn, file lỗi có chủ đích, `expected/` và `output/` trừ khi đang cập nhật baseline.
- Thêm regression test theo hành vi quan sát được khi sửa lỗi; không sửa expected chỉ để đạt PASS.
- Đánh giá 21 ca cần JSON được tạo lại bằng code hiện tại; chạy evaluator trên snapshot cũ không xác minh code mới.
- Khi ghi kết quả, nêu rõ số test chạy/skip/fail, phiên bản runtime và dữ liệu còn thiếu. Không dùng số liệu lịch sử như kết quả vừa chạy.
