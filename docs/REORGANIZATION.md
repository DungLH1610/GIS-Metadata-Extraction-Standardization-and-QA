# Tổ chức lại code để review local

Cập nhật 2026-12-21. Nhánh `review/reorganize-code` tách từ `main` tại `a7735d7`; chỉ commit local, chưa push. Các đợt sửa và kết quả được ghi trong [HISTORY.md](../HISTORY.md), mỗi commit có title/body mô tả phạm vi và kiểm chứng.

## Cấu trúc hiện tại

```text
src/
  __init__.py, __main__.py    # package + python -m src
  cli.py                    # CLI cũ
  batch_processor.py        # duyệt tệp, phân tuyến, chuẩn hóa, đếm
  normalizer.py             # chuẩn hóa record
  records.py                # schema/quality/lỗi dùng chung
  spatial.py                # CRS, bbox affine, độ dài pixel
  constants.py              # schema version và phần mở rộng dùng chung
  extractors/vector.py      # metadata vector
  extractors/raster.py      # metadata raster
  quality/vector.py         # cấu hình, một lượt feature, ghép luật
  quality/raster.py         # CRS/affine, resolution, pixel
  reports/html.py           # HTML offline
  *_extractor.py            # adapter import/demo cũ
  *_quality_checker.py      # adapter import/demo cũ
  html_report_generator.py  # adapter import/demo cũ
tests/                      # 13 file unit test, 12 adapter script, fixture
scripts/                    # 13 implementation script + loader tương thích
docs/                       # chỉ mục, review, môi trường, hợp đồng JSON
schemas/                    # schema JSON offline và mẫu chuẩn hóa
AGENTS.md, CONTEXT.md        # quy ước và ngữ cảnh ngắn ở gốc/các vùng
HISTORY.md                  # lịch sử thao tác theo đợt và commit
```

Không tạo file riêng cho từng luật nhỏ. HTML giữ trong một module; chưa cần thêm tầng template. Raster QA đọc cửa sổ tối đa 512×512, giữ nguyên luật/đầu ra; giới hạn này áp dụng cho mảng NumPy, không phải toàn bộ RAM GDAL. Package init nhẹ, không import sẵn GDAL; cache/bytecode không còn được Git theo dõi.

## Tương thích và thay đổi hành vi

- Giữ `python src/cli.py ...`, bổ sung `python -m src`; giữ cờ ngắn/dài, tham số bắt buộc, default/choices, exit code, class/import và chữ ký hàm cũ.
- Giữ cả `python tests/<script>.py` và `python scripts/<script>.py`. Loader giữ argv, namespace và cấu hình biến toàn cục; benchmark worker/evaluator ở đường dẫn cũ có test riêng.
- Giữ schema `1.0`, kiểu trả về vector/raster, provenance và cách đếm record. Ngoại lệ schema cũ của lỗi batch (`statistics` không có `data_type`) được giữ để tránh đổi interface ngầm.
- Bảy lỗi trong [CODE_REVIEW.md](CODE_REVIEW.md) đã sửa: lỗi QA cấp tệp, thiếu GeoTransform, affine xoay, cột thiếu, ngưỡng NoData, mã R01 và báo cáo đánh giá. Đây là các thay đổi kết quả có chủ đích, có test hồi quy. Thiếu cột bắt buộc/ID báo RV04, không cộng vào số ô NULL/trùng ID.
- Bốn generator QA/error-case không còn ghi file/thư mục khi import. Cần gọi CLI, `main()`, builder hoặc helper để sinh dữ liệu; các hàm/biến cấu hình cũ giữ nguyên. Generator vẫn có thể ghi đè dữ liệu khi được gọi.
- Dữ liệu đầu vào, fixture và báo cáo thực nghiệm đã lưu giữ nguyên. Các đầu ra kiểm chứng nằm trong thư mục tạm.

## Kiểm chứng và giới hạn

- **90/90 test PASS, 0 skip** trên Python 3.12.16 / GDAL 3.13.3 / NumPy 2.5.4 (QGIS runtime). Lệnh cụ thể và ánh xạ test: [tests/CONTEXT.md](../tests/CONTEXT.md).
- Bộ 21 ca lỗi chạy mới: **21/21 khớp**, TP=23, FP=0, TN=2, FN=0. Evaluator tính độ phủ/MISSING; không suy ra crash isolation từ JSON đã lưu.
- Đối chiếu refactor sau sửa lỗi: **55 record trên 4 bộ fixture giống trước refactor** sau bỏ timestamp; **42 chữ ký hàm cũ giữ nguyên**. Thêm fault injection để kiểm tra lỗi giữa layer và xử lý tệp kế tiếp.
- H021 đối chiếu thêm 216 trường hợp pixel và 66 record/4 bộ dữ liệu với code trước tối ưu raster: không đổi (bỏ duy nhất timestamp batch); 9 chữ ký phương thức checker cũ giữ nguyên.
- Kiểm tra generator qua đường dẫn cũ/mới trong thư mục tạm; import không tạo file/thư mục, helper và cấu hình output cũ vẫn hoạt động.
- Recipe Conda đã được kiểm chứng bằng môi trường mới, 90/90 test đạt; có lockfile Windows 64-bit; còn thiếu nguồn Tầng 3 `data/ha_tu_gis_pilot_v1/`; đã kiểm chứng benchmark và crosscheck các mẫu hiện có, giới hạn tải nền/Tầng 3 tại [VALIDATION.md](VALIDATION.md). Chưa chuyển georeference GCP/RPC sang affine.

## Review bằng Git

```powershell
git log --oneline main..review/reorganize-code
git log --format=fuller -- HISTORY.md
git diff -C --stat main...review/reorganize-code
git diff --color-moved main...review/reorganize-code -- src tests scripts
```

Review lần lượt theo commit: tài liệu/chỉ mục → chuyển package/script → giữ tương thích/lịch sử → sửa QA → gom record/CRS/batch → tách QA → generator → lint/format → môi trường/runner → JSON Schema → hằng dùng chung/type hint. Chi tiết ID module/test nằm tại [CODE_INDEX.md](CODE_INDEX.md).
