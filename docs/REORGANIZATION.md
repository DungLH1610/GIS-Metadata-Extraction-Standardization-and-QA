# Tổ chức lại code để review local

Ngày 2026-12-21. Nhánh `review/reorganize-code` tách từ `main` tại `a7735d7`. Lịch sử gồm commit tài liệu/context trước, rồi commit tổ chức code. Không push; `main` giữ nguyên.

## Cấu trúc mới

```text
src/
  __init__.py, __main__.py    # package + python -m src
  cli.py                    # CLI hiện có
  batch_processor.py        # điều phối pipeline
  normalizer.py             # chuẩn hóa record
  extractors/vector.py      # metadata vector
  extractors/raster.py      # metadata raster
  quality/vector.py         # QA vector
  quality/raster.py         # QA raster
  reports/html.py           # HTML offline
  *_extractor.py            # adapter import/demo cũ
  *_quality_checker.py      # adapter import/demo cũ
  html_report_generator.py  # adapter import/demo cũ
tests/                      # 6 file unit test + fixture/expected/output
scripts/                    # 12 script sinh dữ liệu, đánh giá, benchmark
docs/                       # chỉ mục, review lỗi, hướng dẫn này
```

Code và test nghiệp vụ import implementation mới. Adapter xuất chính class đó, không giữ bản sao logic. `src/__init__.py` và các package con không eagerly import GDAL. Năm file bytecode đã bỏ khỏi Git index; `.gitignore` bỏ cache, môi trường `.venv`, đầu ra `output/` và `benchmark_workspace/` mới.

## Cách chạy và tương thích

```powershell
python -B -X utf8 -m src --input <thu_muc_GIS> --output <ket_qua.json> --html <bao_cao.html>
python -B -X utf8 -m unittest discover -s tests -v
```

- Lệnh `python src/cli.py ...` và import `from src.vector_extractor import VectorMetadataExtractor` vẫn dùng được; tương tự bốn module tương thích còn lại.
- Implementation script thực nghiệm ở `scripts/`; cả `python tests/<ten_script>.py` và `python scripts/<ten_script>.py` đều được hỗ trợ qua adapter giữ argv và namespace. Danh sách đủ tại [CODE_INDEX.md](CODE_INDEX.md).
- Chạy từ gốc repository. Dữ liệu, fixture, schema và đầu ra thực nghiệm giữ nguyên đường dẫn; tài liệu lịch sử chưa viết lại hàng loạt.
- `scripts/` có quy ước/context riêng; cần đọc tác động ghi dữ liệu trước khi chạy generator hoặc benchmark.

## Phạm vi và kiểm chứng

- Giữ nguyên thuật toán trong 5 implementation được chuyển, API class, schema `1.0`, luật QA và ý nghĩa exit code. Điều chỉnh import và bootstrap CLI để hỗ trợ chạy dạng package.
- **45/45 unit test PASS, 0 skip** trên Python 3.12.16 / GDAL 3.13.3 / NumPy 2.5.4 (QGIS runtime). 4 test mới kiểm tra import cũ/mới, JSON/HTML tương đương của hai CLI, exit code lỗi và benchmark worker ở đường dẫn mới.
- Sau tổ chức lại, pipeline và evaluator ở vị trí mới chạy lại bộ 21 ca: **21/21 khớp**, TP=23, FP=0, TN=2, FN=0; đầu ra lưu tạm. Đã đối chiếu thân hàm/implementation với `a7735d7`, kiểm tra 135 liên kết nội bộ và chỉ mục đủ 36 file Python.
- [7 lỗi đã review](CODE_REVIEW.md) được sửa ở đợt H005 sau commit tổ chức cấu trúc ban đầu. Chưa có environment lockfile và chưa có dữ liệu nguồn Tầng 3.
- Không tái sinh fixture hoặc chạy lại benchmark/crosscheck đầy đủ. Dữ liệu và bằng chứng thực nghiệm cũ giữ nguyên.

## Review bằng Git

```powershell
git log --oneline main..review/reorganize-code
git diff -C --stat main...review/reorganize-code
git diff --color-moved main...review/reorganize-code -- src tests scripts
```

Ưu tiên kiểm tra import/adapter/entrypoint, các đường dẫn script và cập nhật chỉ mục. Logic extractor/checker/report đã chuyển có thể đối chiếu trực tiếp với bản cũ ở `main`; không cần review lại toàn bộ dữ liệu GIS.

Bổ sung tương thích (H004): 48/48 test PASS, 0 skip; kiểm tra cả benchmark worker cũ/mới, cấu hình evaluator qua module cũ, cờ/default/choices và exit code CLI. Chi tiết các đợt thao tác: [HISTORY.md](../HISTORY.md).
