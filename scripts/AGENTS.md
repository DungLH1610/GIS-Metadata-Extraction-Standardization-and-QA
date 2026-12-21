# Làm việc với script thực nghiệm

- Tra [CONTEXT.md](CONTEXT.md) trước khi chạy; các script có thể ghi đè fixture/báo cáo hoặc xóa lô benchmark.
- Chạy từ gốc repo, giữ nguyên đường dẫn dữ liệu tương đối. Không tự đổi baseline khi chỉ sửa code.
- Generator không ghi file/thư mục khi import. Chỉ gọi `main()`, hàm builder/helper hoặc CLI khi cần sinh dữ liệu; các lời gọi đó vẫn có thể ghi đè fixture.
- Code ứng dụng phải được import từ `src.extractors`, `src.quality`, `src.reports` hoặc module điều phối; không nhân bản logic QA vào script.
- Chấm kết quả code mới bằng JSON mới; ghi đầu ra vào thư mục tạm nếu tác vụ không yêu cầu thay bằng chứng đã lưu.
- Nếu thay đường dẫn script/CLI, cập nhật README/chỉ mục và test entrypoint liên quan. Ghi rõ dữ liệu thiếu, môi trường và kết quả vừa chạy.
- Giữ các lệnh `python tests/<script>.py`, tham số và interface cũ qua adapter; dùng `_compat.py` để giữ namespace và argv. Ghi thao tác vào `../HISTORY.md`.
