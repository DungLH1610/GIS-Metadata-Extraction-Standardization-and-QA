# Hướng dẫn agent

Áp dụng cho repository này; chỉ dẫn trong thư mục con bổ sung cho phạm vi đó.

## Đọc tối thiểu

- Đọc [CONTEXT.md](CONTEXT.md) để nắm trạng thái; chọn đúng nhánh trong [chỉ mục](docs/CODE_INDEX.md).
- Chỉ đọc `CONTEXT.md` của vùng đang làm (`src`, `tests`, `scripts`, `data`), rồi tìm symbol cần sửa. Không nạp toàn bộ các context, báo cáo hay dữ liệu.
- Tìm code bằng `rg -n "ten_symbol" src tests scripts -g "*.py"`; liệt kê bằng `rg --files src tests scripts -g "*.py"`.
- Không quét nội dung `.git`, `.agents`, dữ liệu GIS, `__pycache__`, JSON/HTML đã sinh, `tuan_1/sample_data` nếu tác vụ không cần.

## Quy ước làm việc

- Trao đổi và viết tài liệu bằng tiếng Việt UTF-8; giữ tên API/code hiện có.
- Comment/docstring và title/body commit ưu tiên tiếng Việt; tên file, hàm, lớp, biến dùng tiếng Anh ngắn gọn, theo quy tắc Python hiện có.
- Giữ CLI và interface cũ: đường dẫn gọi, cờ ngắn/dài, tham số bắt buộc, giá trị mặc định/choices, exit code, import, chữ ký hàm/lớp và cấu trúc đầu ra. Khi di chuyển phải có adapter tương thích; sửa lỗi nghiệp vụ cần regression test và ghi rõ hành vi thay đổi.
- Commit local theo từng phần hoàn chỉnh, có title/body mô tả thay đổi và kiểm chứng; tiếp tục trên nhánh review, chưa push.
- Phạm vi: CLI Python, GIS mỏ lộ thiên 2D/2.5D, GPKG/SHP/GeoJSON/GeoTIFF. Chi tiết: [đặc tả](dac_ta_va_pham_vi.md).
- Chạy lệnh tại gốc repository. Dùng Python có `osgeo` và `numpy`; cách chạy đã xác minh nằm trong [tests/CONTEXT.md](tests/CONTEXT.md).
- Khi sửa logic, chạy test liên quan; chạy đủ suite nếu thay pipeline/schema. Phân biệt lỗi môi trường, test thất bại và test bị skip.
- Lint/format theo `pyproject.toml`, UTF-8/newline theo `.editorconfig` và `.gitattributes`. Giữ ngoại lệ bootstrap import của entrypoint cũ; không dùng autofix không an toàn.
- Cổng kiểm tra chung: `python -B -X utf8 scripts/check.py` (thêm `--strict-runtime` khi đối chiếu baseline); thiết lập tại [DEVELOPMENT.md](docs/DEVELOPMENT.md). Không cài công cụ đè vào runtime QGIS.
- Dùng `-B` khi chạy Python để hạn chế bytecode thừa; cache đã được bỏ khỏi Git và ignore. Đặt đầu ra thử nghiệm trong thư mục tạm, ngoài thư mục GIS đầu vào.
- Giữ nguyên fixture, ground truth và báo cáo thực nghiệm trừ khi tác vụ yêu cầu cập nhật chúng. Script sinh dữ liệu có thể xóa/ghi đè dữ liệu cũ.

## Duy trì context

- Code và kết quả chạy thực tế là căn cứ; context là bản tóm tắt, không phải cam kết mọi lỗi đã sửa.
- Khi đổi API, luồng xử lý hoặc fixture, chỉ cập nhật context/chỉ mục liên quan. Ghi ngày và môi trường cho kết quả kiểm thử.
- Giữ `AGENTS.md` ngắn, chỉ chứa quy ước; kiến trúc đặt ở context, phát hiện lỗi đặt ở [CODE_REVIEW.md](docs/CODE_REVIEW.md).
- Không sao chép toàn bộ code, log hoặc lịch sử hội thoại vào context; không tạo một context cho mỗi file.
- Mọi đợt thao tác phải cập nhật [HISTORY.md](HISTORY.md) trong cùng commit: ngày, phạm vi/file, thay đổi, tương thích, lệnh/kết quả kiểm tra, lỗi hoặc giới hạn còn lại, nhánh/commit. Ghi mã commit đã có; commit chứa mục mới tra bằng `git log -- HISTORY.md`, không tự ghi mã commit chưa tồn tại.
- HISTORY là nhật ký hành động và kết quả, không chép suy nghĩ nội bộ/log dài; chỉ đọc phần cuối hoặc mục liên quan để tiết kiệm context. Phân biệt việc đã làm với đề xuất chưa triển khai.
