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
- Recipe Conda và prefix mới tái tạo trực tiếp từ lockfile Windows 64-bit đều đạt 90/90 test; H023 đối chiếu 71/71 URL/build/checksum khớp. Còn thiếu nguồn Tầng 3 `data/ha_tu_gis_pilot_v1/`; đã kiểm chứng benchmark và crosscheck các mẫu hiện có, giới hạn tải nền/Tầng 3 tại [VALIDATION.md](VALIDATION.md). Chưa chuyển georeference GCP/RPC sang affine.

## Rà cuối nhánh — H024

Mốc `main=a7735d7`, nhánh được rà tới `d91b3e7`: 22 commit, 99 đường dẫn theo dõi có diff. [Bằng chứng review](validation/2026-12-21-review.json) lưu ánh xạ API và các khác biệt đầu ra. Commit chứa mục này chỉ bổ sung tài liệu/bằng chứng.

- **84 chữ ký cũ giữ nguyên**: 40 hàm/phương thức trong src, 44 trong script chuyển từ tests sang scripts; đối chiếu tham số, mặc định, annotation và decorator bằng AST. 5 adapter class và 12 adapter script vẫn có kiểm thử riêng.
- Parser CLI cũ giữ cờ, dest, required, default, choices, nargs và help. Bộ test đã chạy xác minh đường dẫn CLI cũ/mới và exit code 0/1/2. Không thêm validation schema vào CLI ứng dụng.
- **41 thân test gốc giữ nguyên AST**; thay đổi tại các file test gốc chỉ là import implementation mới/format. Suite hiện có 90 test, không sửa expected để làm test đạt.
- Chạy main snapshot và code hiện tại trong hai tiến trình riêng trên 4 bộ dữ liệu, cùng runtime Conda từ lockfile: **66 record**, cùng số tệp/bản ghi và cấu trúc dict. Bỏ duy nhất timestamp batch khi so sánh. Có **15 khác biệt đã giải thích**: 4 check RV04 cho cột bắt buộc bị thiếu, 4 giá trị bộ đếm vector/error tương ứng, 7 thông báo NoData/georeference được sửa. Đây là thay đổi QA có chủ đích so với main, không phải yêu cầu đầu ra giống tuyệt đối với main.
- Bảy lỗi CR-01–CR-07 và các ca biên không xuất hiện trong bốn bộ dữ liệu này có regression test riêng; xem [CODE_REVIEW.md](CODE_REVIEW.md). Trong phạm vi đối chiếu không phát hiện khác biệt đầu ra chưa được giải thích.
- GIS/fixture/expected/output/ground truth/template gốc không có diff; dưới data chỉ thêm AGENTS/CONTEXT. Xóa khỏi Git 5 file bytecode cũ có chủ đích. Main giữ nguyên; không merge hoặc push.

Tại H024, bộ requirements/test/UML chưa thuộc phạm vi commit. Theo yêu cầu tiếp theo, H025 rà soát và đưa bộ tài liệu này cùng bằng chứng nghiệm thu vào Git; tra [chỉ mục tài liệu](CONTEXT.md). Các số liệu H024 ở trên vẫn mô tả snapshot của đợt đó.

Giới hạn: nguồn nghiệm thu Tầng 3 được H025 xác minh ở thư mục ngoài repository, phải cấp riêng khi clone; cache hệ điều hành/tải nền chưa được kiểm soát cho benchmark luận văn; bộ nhớ driver/cache GDAL chưa có giới hạn tổng. Markdown crosscheck vector còn ghi đường dẫn log mặc định khi cấu hình bị override; số đo/log thực tế của đợt kiểm chứng được lưu riêng. Kiểm chứng lockfile dùng cache offline và .devtools đã ghim, chưa kiểm tra tải gói từ mạng trên máy khác.

## Review bằng Git

```powershell
git log --oneline main..review/reorganize-code
git log --format=fuller -- HISTORY.md
git diff -C --stat main...review/reorganize-code
git diff --color-moved main...review/reorganize-code -- src tests scripts
```

Đọc theo nhóm dưới đây để tách thay đổi cấu trúc, sửa nghiệp vụ và bằng chứng. Mã commit là các mốc đã tồn tại; không cần chạy lại generator hoặc ghi đè fixture để review.

| Nhóm | Commit chính | Điểm cần xem |
| --- | --- | --- |
| Chỉ mục, package, tương thích | `f7b05c1`, `b92d1d4`, `e0e9967` | 5 implementation mới, 17 adapter, entrypoint cũ, HISTORY H001–H004 |
| Sửa QA có chủ đích | `e01587d` | CR-01–CR-07, ngưỡng NoData, affine, thiếu cột, lỗi cấp tệp, evaluator |
| Chia nhỏ logic, import generator | `68c5de5`, `3fb03d6`, `8e0fbbf` | record/CRS dùng chung, batch/QA, ngừng ghi dữ liệu khi import |
| Lint, hợp đồng và hằng | `f64d49f`, `e96aa3c`, `c57d250` | Format, JSON Schema chỉ dùng khi phát triển, set class độc lập |
| Runtime và tái lập | `8cda3e7`, `f503517`, `d91b3e7` | Runner strict, recipe, lockfile, 90/90 test trong prefix mới |
| Sửa phương pháp đo | `7964585`, `a07c3c3`, `dda65b2` | HANDLE Windows, tham chiếu affine, độ phủ tệp thực; giữ khóa CSV/JSON cũ |
| Giới hạn mảng raster | `bdfd6e3` | Cửa sổ 512×512, tổng hợp toàn ảnh, lỗi đọc giữa chừng, 6 test mới |
| Bằng chứng thực nghiệm | `16342b3`, `c34d458`, `4c6ae98` | Phân biệt từng lượt đo, phạm vi/cấu hình cache và dữ liệu thiếu |

Ví dụ tập trung vào thay đổi nghiệp vụ: `git show e01587d -- src tests/test_regressions.py`; xem tối ưu bộ nhớ: `git show bdfd6e3 -- src/quality/raster.py tests/test_raster_windows.py`. Hai commit `a2bd973`, `fe1332b` chỉ ghi kế hoạch/mức suy luận trong lịch sử. Chi tiết ID module/test nằm tại [CODE_INDEX.md](CODE_INDEX.md).
