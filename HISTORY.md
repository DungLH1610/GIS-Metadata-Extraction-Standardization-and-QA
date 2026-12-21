# Lịch sử thao tác

Ngày theo Asia/Saigon. Nhật ký ghi hành động/kết quả theo thứ tự; Git là nguồn đối chiếu diff. Mỗi phần triển khai cập nhật file này trong cùng commit. Xem commit của mục mới bằng `git log --oneline -- HISTORY.md`; không ghi mã commit chưa tồn tại.

## H001 — 2026-12-21 — Rà soát và lập chỉ mục

- Kiểm tra repository có sẵn tại `a7735d7`; đọc quy ước cấp trên, 8 module lõi, 5 file test và công cụ thực nghiệm liên quan.
- Tạo `AGENTS.md`/`CONTEXT.md` ở gốc, `src/`, `tests/`, `data/`, cùng `docs/CODE_INDEX.md`, `docs/CODE_REVIEW.md`; cập nhật README về môi trường/dữ liệu thiếu và kết quả thực nghiệm.
- Tìm runtime dùng được: Python của QGIS tại `python-qgis-ltr.bat (QGIS bin trên PATH)`; Python 3.12.16, GDAL 3.13.3, NumPy 2.5.4. Python/conda không trên PATH; Miniconda base thiếu thư viện GIS.
- Kiểm chứng: `-B -X utf8 -m unittest discover -s tests -v` đạt 41/41, không skip; chạy mới và chấm 21 ca lỗi đạt 21/21, TP=23, FP=0, TN=2, FN=0; kiểm tra 97 link và chỉ mục 25 file Python.
- Tái hiện 7 vấn đề CR-01–CR-07 bằng dữ liệu tạm/fault injection; chi tiết trong CODE_REVIEW. Chưa sửa logic ở giai đoạn này. Không ghi đè fixture/báo cáo thực nghiệm.
- Chưa có `environment.yml` và dữ liệu nguồn Tầng 3; chưa chạy lại benchmark/crosscheck đầy đủ. Ghi nhận lệch tên DEM trong provenance.
- Các tài liệu được lưu bằng commit local `f7b05c1` ở giai đoạn H002.

## H002 — 2026-12-21 — Tạo nhánh và tổ chức code

- Dùng Git local hiện có, tạo/chuyển sang `review/reorganize-code` từ `main` (`a7735d7`); không khởi tạo lại repository.
- Commit `f7b05c1`: chỉ mục, quy ước agent, context và review từ H001.
- Chuyển 5 implementation vào `src/extractors/`, `src/quality/`, `src/reports/`; giữ 5 adapter import/demo cũ. Thêm package/`python -m src`, giữ `python src/cli.py`.
- Chuyển 12 script thực nghiệm từ `tests/` sang `scripts/`. Tại thời điểm commit này chưa có adapter cho 12 lệnh script cũ; H004 bổ sung để đáp ứng yêu cầu tương thích đầy đủ.
- Thêm 4 test entrypoint, cập nhật import, chỉ mục/context/README, thêm hướng dẫn `docs/REORGANIZATION.md`, quy ước/context cho `scripts/`.
- Bỏ 5 `.pyc` khỏi Git index (giữ file local); thêm ignore cache, `.venv`, `output/`, `benchmark_workspace/`.
- Kiểm chứng: 45/45 test, không skip; 21/21 ca lỗi; 135 link, chỉ mục/syntax 36 file Python. Đối chiếu implementation và thân hàm với `a7735d7`: giữ logic, chỉ đổi import/path/entrypoint.
- Kiểm tra tĩnh ban đầu vướng PATH của QGIS không tìm thấy Git và khác newline cuối file; đã dùng đường dẫn Git tuyệt đối, chuẩn hóa newline khi so sánh và kiểm tra lại đạt.
- Commit `b92d1d4`: tổ chức module/script. Working tree sạch sau commit; `main` giữ nguyên; chưa push. 7 lỗi QA còn mở tại thời điểm này.

## H003 — 2026-12-21 — Đánh giá nhu cầu tách nhỏ tiếp

- Đọc lại cấu trúc/module; đề xuất gom record và logic không gian, tách QA/batch theo trách nhiệm, đưa generator vào `main()`.
- Đề xuất ưu tiên regression test và 7 lỗi đã review trước; HTML/CSS tách sau khi cần.
- Đây là bước tư vấn, chưa thay đổi file hoặc tạo commit; không ghi nhận các đề xuất là đã hoàn thành.

## H004 — 2026-12-21 — Giữ tương thích và ghi lịch sử

- Người dùng chốt giữ CLI, tham số, interface cũ; mọi đợt thao tác cập nhật HISTORY. Sau đó duyệt triển khai, yêu cầu commit local thường xuyên với title/body phù hợp, ưu tiên comment tiếng Việt, tên code tiếng Anh.
- Bổ sung các nguyên tắc vào AGENTS; tạo HISTORY và ghi lại H001–H003 từ kết quả đã quan sát.
- Khôi phục 12 đường dẫn `tests/<script>.py` bằng adapter vào `scripts/`; loader giữ argv, main guard và namespace để cấu hình biến toàn cục qua API cũ vẫn có tác dụng.
- Bổ sung kiểm thử tên cờ/default/choices CLI, exit code lỗi tham số, API evaluator ở đường dẫn cũ; kiểm thử benchmark worker qua cả đường dẫn cũ và mới.
- Kiểm chứng: 48/48 test PASS, 0 skip bằng QGIS Python; kiểm tra chuyển tiếp 12 adapter bằng mock, không chạy generator. Cập nhật README/context/chỉ mục. Bảy lỗi QA vẫn mở, sẽ sửa trong các commit tiếp theo trên `review/reorganize-code`; chưa push.

## H005 — 2026-12-21 — Sửa bảy lỗi QA và đánh giá

- Sau commit tương thích `e0e9967`, thêm 10 test hồi quy bằng dữ liệu tạm: chạy code cũ tái hiện 17 failure/subtest + 1 error; sau sửa 10/10 đạt.
- CR-01: chuyển lỗi QA cấp tệp tới tất cả layer, sao chép quality độc lập; batch ghi ERROR đúng. CR-04: thiếu cột bắt buộc/ID báo RV04/ERROR kể cả layer rỗng, không tăng bộ đếm ô NULL hoặc trùng ID. CR-06: mã thiếu CRS thống nhất R01.
- CR-02/03: kiểm tra GeoTransform nullable độc lập CRS; không có affine thì extent/resolution None. Thêm `src/spatial.py` dùng bốn góc và độ dài vector pixel cho ảnh xoay/xiên. Affine identity khai báo rõ vẫn hợp lệ; chưa xử lý GCP/RPC thay affine.
- CR-05: so ngưỡng NoData trên tỷ lệ thật; chỉ toàn bộ pixel NoData mới RR03/ERROR. Giữ trường nodata_ratio làm tròn 2 chữ số theo API cũ; thông báo dùng tỷ lệ thực.
- CR-07: evaluator không tính ca MISSING là TN, báo độ phủ thực, bỏ kết luận crash isolation ghi cứng. Giữ hàm evaluate và các biến cấu hình/CLI cũ.
- Giữ schema, chữ ký hàm/class, tham số và exit code. Các giá trị QA/metadata sai nói trên thay đổi có chủ đích. Cập nhật review/chỉ mục/context; chưa tái sinh fixture/báo cáo đã lưu.
- Kiểm chứng: 58/58 test PASS, 0 skip; chạy mới bộ lỗi đạt 21/21 khớp, TP=23 FP=0 TN=2 FN=0, coverage 21/21, MISSING=0. Đầu ra trong thư mục tạm. Bộ batch_test_data nay có 5 ERROR thay vì 3 do phát hiện thêm thiếu cột bắt buộc, tổng vẫn 17 record. Patch đầu tiên không khớp một dòng, không áp dụng; đã đọc lại và sửa đúng. Commit local trên nhánh review, chưa push.

## H006 — 2026-12-21 — Gom record/CRS và tách điều phối batch

- Sau commit QA `e01587d`, thêm `src/records.py` dùng chung record, quality và lỗi; hai extractor dùng cùng hàm đọc CRS trong `src/spatial.py`. Giữ mặc định provenance, kiểu trả về, schema và chữ ký cũ; lỗi batch vẫn không có `statistics.data_type` như API trước đó.
- Tách batch thành duyệt tệp, trích/ghép QA, chuẩn hóa từng record và điều phối/đếm. Giữ thứ tự, kiểm tra QA theo record đầu, record đã xử lý trước lỗi layer sau, và ranh giới cô lập ngoại lệ từng tệp gồm cả bước đếm.
- Thêm 2 test hợp đồng: schema/mặc định/dict độc lập; lỗi chuẩn hóa layer giữa vẫn giữ layer trước và xử lý tệp kế tiếp. Suite 60/60 PASS, 0 skip; kiểm tra lại nhóm batch/pipeline sau rà soát phạm vi try-except.
- Đối chiếu 55 record trên 4 bộ fixture (17 + 6 + 7 + 25) với snapshot tạm ở `e01587d`: đầu ra giống hoàn toàn sau bỏ timestamp. AST xác nhận 42 chữ ký hàm cũ không đổi. Snapshot nằm ngoài repo, không thay fixture/báo cáo.
- Cập nhật context/chỉ mục. Một lệnh rg ban đầu dùng glob kiểu shell không chạy trên Windows; các tìm kiếm sau dùng `rg ... scripts -g '*.py'`. Commit local trên nhánh review; chưa push.

## H007 — 2026-12-21 — Tách hàm QA theo trách nhiệm

- Sau commit `68c5de5`, tách vector QA thành lấy cấu hình/schema, quét feature một lượt, kiểm tra kiểu geometry và tổng hợp quality. `_evaluate_layer` còn 40 dòng; vòng quét 44 dòng, không quét lại cho từng luật.
- Raster `check` còn 38 dòng quản lý mở/đóng và ngoại lệ; tách kiểm tra CRS/affine, resolution, pixel và ghép kết quả. Dùng factory quality chung cho cả hai checker.
- Không đổi API, luật, mức lỗi, thứ tự/thông báo check hoặc cách đếm. Raster vẫn đọc cả band; chưa phải tối ưu RAM theo block.
- Kiểm chứng: 60/60 test PASS, 0 skip; 55 record từ bốn bộ fixture giống snapshot trước refactor (trừ timestamp), 42 chữ ký cũ giữ nguyên. Cập nhật context/chỉ mục; dữ liệu/báo cáo cũ không sửa. Commit local trên nhánh review, chưa push.

## H008 — 2026-12-21 — Generator không ghi dữ liệu khi import và chốt review

- Sau commit `3fb03d6`, đưa lệnh sinh fixture QA vào `main()` có main guard; chuyển tạo thư mục của hai generator error-case vào builder/helper. Giữ hàm cũ, chữ ký, biến cấu hình và các biến dữ liệu mẫu ở phạm vi module. Import không tạo file/thư mục; gọi CLI/main/builder/helper vẫn sinh dữ liệu như trước.
- Thêm 3 test: import cả bốn generator qua đường dẫn mới/cũ không ghi dữ liệu; CLI vector/raster cũ/mới tạo đủ fixture và cùng kết quả QA; helper/biến mẫu/cấu hình OUT_DIR cũ vẫn hoạt động. Mọi fixture thử tạo trong TemporaryDirectory, không sinh lại bộ gốc.
- Kiểm chứng generator 3/3 PASS; suite cuối **63/63 PASS, 0 skip**, runtime QGIS như H001. Cảnh báo GDAL từ fixture lỗi có chủ đích; không có test lỗi/skip. Bộ lỗi 21/21 và đối chiếu 55 record đã xác minh ở H005–H007, không đổi logic GIS ở H008.
- Kiểm tra tĩnh: **55 file Python** đúng cú pháp; **154 link** nội bộ ở README/AGENTS/context/chỉ mục/review hợp lệ; AST đối chiếu **44 chữ ký hàm script cũ** với `b92d1d4`, đủ **12 adapter**. 42 chữ ký src đã xác minh ở H007.
- Cập nhật README, quy ước/context, bảng test/chỉ mục và viết lại hướng dẫn review theo trạng thái cuối. Sửa số test và bảng Markdown trong lượt rà cuối. Một patch định thay cả file hướng dẫn bằng delete/add bị từ chối trước khi ghi; đã ghi UTF-8 và kiểm tra lại thành công.
- Git xác nhận nhánh `review/reorganize-code`, `main` vẫn tại `a7735d7`; không có diff fixture/expected/output hoặc dữ liệu/báo cáo thực nghiệm so với main. Commit từng phần có title/body tiếng Việt, chỉ local, chưa push; commit chứa mục này tra bằng `git log -- HISTORY.md`.
- Phạm vi còn lại: chưa có environment lockfile/nguồn Tầng 3; chưa chạy lại benchmark/crosscheck đầy đủ, chưa tối ưu raster theo block hoặc hỗ trợ GCP/RPC thay affine. HTML/CSS giữ một module theo đề xuất ưu tiên trước đó.

## H009 — 2026-12-21 — Đánh giá phần dọn code còn lại

- Rà trạng thái sau `8e0fbbf`: working tree sạch; đọc context, review, normalizer, record, HTML, template và tìm cấu hình công cụ. Không thay logic hay chạy lại suite; 63/63 là kết quả H008.
- Cấu trúc lõi hiện đủ rõ, chưa cần chia thêm module. Vẫn có hằng schema/định dạng lặp giữa class; một số helper thiếu type hint và cách trình bày import/dòng dài chưa thống nhất.
- Đề xuất vòng dọn nhẹ: cấu hình lint/format và quy ước UTF-8/newline; chỉnh import/format/type hint nội bộ; bổ sung cấu hình môi trường tái lập và lệnh kiểm tra chung. Chưa thấy pyproject.toml, .editorconfig hoặc manifest dependency trong checkout.
- Đề xuất mô tả/kiểm thử hợp đồng schema hiện hành: phân biệt record thô/chuẩn hóa và ngoại lệ lỗi batch. Template hiện chưa có identification.data_type; không tự đổi JSON đầu ra để khớp template. Chỉ gom hằng dùng chung khi giữ được thuộc tính class/API cũ.
- Giữ adapter tương thích. Tách HTML/CSS hoặc script thực nghiệm chỉ khi có nhu cầu mở rộng; xử lý raster theo block cần đo hiệu năng và kiểm tra kết quả riêng.
- Đây là đánh giá và đề xuất chưa triển khai. Chỉ cập nhật HISTORY và commit tài liệu local trên `review/reorganize-code`; chưa push.

## H010 — 2026-12-21 — Đề xuất mức suy luận cho vòng dọn nhẹ

- Dùng skill OpenAI Docs, đọc trang chính thức về GPT-6 Astra và điều khiển model trong Codex: https://developers.openai.com/api/docs/models/gpt-6-astra và https://learn.chatgpt.com/docs/models?surface=app.
- Đề xuất theo phạm vi H009: Low/Light cho format/import/tài liệu; Medium cho môi trường, gom hằng và thực hiện vòng dọn; High cho schema, tương thích và ca lỗi khó. Chưa thấy cần Extra High/Max cho phạm vi hiện tại. Đây là đánh giá công việc, không phải cam kết benchmark giữa các mức.
- Phiên hiện tại không có công cụ đổi model/mức suy luận của chính phiên đang chạy; người dùng chọn trong giao diện hoặc /model ở CLI. Có thể cấu hình model/mức riêng khi người dùng yêu cầu giao việc cho agent phụ; chưa tạo agent hay đổi thiết lập.
- Chưa triển khai phần dọn mới, chưa chạy lại test. Chỉ lưu tư vấn vào HISTORY và commit local; chưa push.

## H011 — 2026-12-21 — Cấu hình lint/format và chuẩn hóa mã nguồn

- Người dùng duyệt thực hiện H009 theo thứ tự, đang chọn Medium; yêu cầu báo nếu cần đổi mức. Chưa phát sinh nhu cầu nâng mức, không đổi thiết lập model và không dùng agent phụ.
- Thêm `pyproject.toml` cho Ruff (E4/E7/E9/F/I, dòng 100 ký tự, target Python 3.10), `.editorconfig`, `.gitattributes`; ngoại lệ E402 giới hạn ở entrypoint cần bootstrap sys.path. Không renormalize dữ liệu GIS/báo cáo cũ.
- Cài công cụ vào `.devtools` riêng trong repo, không thay Python/QGIS hệ thống; thêm ignore. Lần tải đầu bị sandbox chặn socket, lần chạy với quyền mạng được duyệt đã thành công. Ghim Ruff 0.17.8, jsonschema 4.26.0 và dependency trong `requirements-dev.txt`; jsonschema chuẩn bị cho bước hợp đồng schema.
- Ruff sửa 22 vấn đề: sắp xếp import, bỏ import Union không dùng và tiền tố f của chuỗi hằng; định dạng 31 file. Giữ tên/API, nội dung thông báo và thứ tự xử lý. Nguồn cấu hình: https://docs.astral.sh/ruff/configuration/.
- Kiểm chứng: Ruff check PASS, format check 55 file PASS; AST 55 file giống trước sau khi bỏ import và quy chuỗi f hằng về chuỗi thường; suite QGIS **63/63 PASS, 0 skip**. Cập nhật quy ước/context, commit local trên nhánh review; chưa push.

## H012 — 2026-12-21 — Môi trường và cổng kiểm tra chung

- Sau commit `f64d49f`, thêm `runtime.json` ghi mốc QGIS thực đo; `environment.yml` ghim Python/GDAL/NumPy theo mốc này. Recipe Conda chưa được tạo mới để xác minh và không được gọi là lockfile build/platform.
- Thêm `scripts/check.py`: nạp công cụ local, kiểm tra phiên bản dependency, driver vector/GeoTIFF và cầu nối GDAL/NumPy bằng raster trong RAM, rồi lint/format check và unittest. Có stage riêng; strict-runtime từ chối lệch phiên bản. Suite rỗng/skip/fail trả lỗi, giữ cwd caller sau test.
- Thêm 3 test cho lỗi môi trường, strict runtime, và kết quả suite rỗng/skip/fail/success. Runner không cài gói, sửa format hay tái sinh fixture; không thay CLI ứng dụng hoặc 12 script cũ.
- `docs/DEVELOPMENT.md` hướng dẫn cài công cụ riêng trong `.devtools`, lệnh QGIS/Conda và phân biệt baseline với recipe chưa kiểm chứng; cập nhật README/context/chỉ mục/AGENTS. Nguồn cài GDAL: https://gdal.org/en/stable/api/python/python_bindings.html.
- Kiểm chứng lệnh chung `scripts/check.py --strict-runtime`: runtime khớp, lint PASS, format 57 file PASS, **66/66 test PASS, 0 skip**. Gọi stage environment từ thư mục tạm ngoài repo cũng đạt. Chưa tạo môi trường Conda mới; không thay GDAL/NumPy QGIS, dữ liệu và báo cáo cũ. Commit local, chưa push; tiếp tục mức Medium.

## H013 — 2026-12-21 — Mô tả và kiểm thử hợp đồng JSON hiện hành

- Sau `8cda3e7`, thêm JSON Schema Draft 2020-12 cho ba dạng record thô/chuẩn hóa/lỗi batch và báo cáo batch; giữ ngoại lệ lỗi batch thiếu statistics.data_type. Giữ template gốc, thêm ví dụ chuẩn hóa riêng. Không thêm validator vào CLI hay thay output/API Python.
- Thêm 6 test dùng registry offline, dữ liệu GIS tạm, kiểm tra schema/example, dữ liệu thật, lỗi extractor/batch, tổng record và cấu trúc sai. Chuỗi provenance/source_url/data_type tùy chỉnh của API vẫn được chấp nhận. Tài liệu giải thích phạm vi schema chặt và dict mở rộng của normalizer.
- Kiểm chứng: 6/6 test mới; runner strict runtime đạt **72/72 PASS, 0 skip**, Ruff lint và format 58 file PASS. Validate thêm **55 record trên 4 bộ fixture** thành công; lưu snapshot tạm và 42 chữ ký class để đối chiếu đợt gom hằng tiếp theo. Không ghi vào fixture/báo cáo cũ.
- Sau H012, format check phát hiện newline CRLF trong working copy scripts/check.py do bước ghi file; đã dùng Ruff sửa LF và kiểm tra lại thành công. Git không có thay đổi logic ở file này. Cập nhật context/chỉ mục/review và sửa số test H011 bị thay nhầm khi cập nhật tổng hiện tại.
- Commit local trên nhánh review; chưa push. Tiếp tục Medium; chưa có tình huống cần nâng mức. Giới hạn Conda/Tầng 3/benchmark như H012.

## H014 — 2026-12-21 — Gom hằng, bổ sung type hint và chốt vòng dọn nhẹ

- Sau `e96aa3c`, thêm src/constants.py cho schema version và phần mở rộng vector/raster. Giữ tên/giá trị thuộc tính class cũ; mỗi class có set mutable riêng, không chia sẻ tập có thể sửa giữa extractor/checker/batch. Override SCHEMA_VERSION trên class vẫn truyền tới đầu ra.
- Bổ sung type hint cho factory record và helper affine được tạo trong đợt refactor; giữ tên/thứ tự tham số, mặc định và logic. Không thêm dependency GDAL vào spatial.py; không sửa chữ ký class/CLI cũ.
- Thêm 2 test hợp đồng cho set độc lập và override schema version. Runner strict runtime: **74/74 PASS, 0 skip**, lint PASS, format **59 file PASS**. Cảnh báo GDAL thuộc fixture lỗi có chủ đích, không có test thất bại.
- Đối chiếu snapshot H013: **55 record/4 bộ fixture không đổi** sau bỏ timestamp; **42 chữ ký hàm class không đổi**; AST 59 file hợp lệ. Kiểm tra link nội bộ tài liệu thành công. Cập nhật tổng test, chỉ mục C11/T15 và context liên quan.
- So với main, dữ liệu GIS/fixture/expected/output và template gốc không đổi; data chỉ thêm AGENTS/CONTEXT từ các đợt trước. Main vẫn ở a7735d7, tiếp tục nhánh review/reorganize-code; commit local có title/body tiếng Việt, chưa push.
- Hoàn thành các mục dọn nhẹ H009 trong phạm vi đã duyệt. Medium đủ cho đợt này; không đổi model/mức hoặc giao agent phụ. Recipe Conda chưa được tạo mới để kiểm chứng, chưa có lockfile build; thiếu nguồn Tầng 3 và chưa chạy lại benchmark/crosscheck đầy đủ. Không tách thêm HTML/CSS hay tối ưu raster theo block khi chưa có yêu cầu/đo đạc riêng.

## H015 — 2026-12-21 — Kiểm chứng thực nghiệm và sửa phép đo RAM Windows

- Người dùng yêu cầu tiếp tục, báo trước khi cần nâng mức. Tiếp tục Medium, rà script benchmark/crosscheck và thử solver Conda dry-run với cache/prefix tạm, không sửa runtime QGIS. Kết quả môi trường sẽ chốt ở mục tiếp theo.
- Sinh riêng các lô 10/100/500 từ nguồn có sẵn trong benchmark_workspace/review_v7wi9pz4; không xóa lô cũ. Benchmark 4 kịch bản × 3 lượt hoàn tất, nhưng peak_ram_mb đều None. Đối chiếu nguồn Windows xác định thiếu argtypes/restype cho HANDLE trong ctypes; sửa prototype GetCurrentProcess/GetProcessMemoryInfo, giữ API và các khóa JSON cũ. Probe sau sửa đọc được 21.12 MB.
- Nguồn Win32: https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-getprocessmemoryinfo và https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getcurrentprocess. HANDLE dùng độ rộng con trỏ; lỗi gọi API trước đây bị nhánh except/return None che khuất.
- Bổ sung assertion RAM dương trên Windows trong test worker cũ/mới hiện có; không tăng số test. Runner strict: **74/74 PASS, 0 skip**, lint/format 59 file PASS. Chỉ sửa script đo lường, không sửa pipeline GIS/CLI hay fixture.
- Crosscheck với JSON mới: 3 tệp vector/8 layer đạt **40/40 tiêu chí**, 2 raster đạt **14/14**; 5 mẫu Tầng 3 thiếu được ghi riêng, không thay thế dữ liệu. Log/JSON/CSV/MD nằm trong workspace thử, báo cáo gốc giữ nguyên.
- Phát hiện còn cần xử lý riêng: benchmark ghi cứng crash_isolation_pct và nhãn cache không phải phép đo cache cold được kiểm soát; crosscheck raster dùng thành phần đường chéo affine cho resolution. Chưa coi các chỉ số này là bằng chứng tổng quát. Đang chạy lại sau sửa RAM; sẽ chốt số liệu cùng giới hạn ở H016. Commit local, chưa push.

## H016 — 2026-12-21 — Lưu bằng chứng benchmark và crosscheck mới

- Sau `7964585`, chạy lại 12 lượt; RAM dương ở tất cả lượt. Bốn kịch bản 10/100/500/DEM có trung vị lần lượt 0.2660/1.4024/7.0033/0.4645 giây, peak RAM tối đa 72.68/73.61/81.64/137.10 MiB. Solver Conda và test chạy trùng một phần nên đây là kiểm chứng vận hành, không phải baseline hiệu năng cô lập hay phép so sánh tốc độ trước/sau.
- Kiểm tra độc lập đủ 12 output: tập đường dẫn record chuẩn hóa khớp chính xác tập tệp GIS đầu vào; tổng bộ đếm khớp số record. Ca thiếu CRS là R01/WARNING, giải thích 4/5 và 20/25 record ERROR ở các lô chèn lỗi, không phải mất record. Chưa dùng tỷ lệ ghi cứng của script làm bằng chứng.
- Thêm docs/VALIDATION.md và docs/validation/2026-12-21.json, giữ số đo từng lượt, môi trường, phạm vi crosscheck và 5 nguồn còn thiếu. Loại chỉ số crash_isolation_pct ghi cứng khỏi bản bằng chứng gọn; giữ raw output local trong benchmark_workspace. Cập nhật context/chỉ mục liên quan; dữ liệu/báo cáo cũ không đổi.
- Conda 4.14.0 dry-run trên conda-forge win-64 thành công với đúng Python/GDAL/NumPy đã ghim. Tiếp tục tạo môi trường tạm riêng, chưa kết luận chạy test được. Lần gọi tạo đầu bị lỗi quyền ghi log trong workspace trước khi Conda chạy; chuyển log sang TEMP và chạy lại. Không cập nhật Conda base/QGIS. Kiểm tra process bằng CIM bị hệ thống từ chối, không thay quyền hệ thống.
- Các đợt sửa tiếp theo cần xử lý riêng phương pháp đo cô lập lỗi/cache, crosscheck affine xoay và dữ liệu Tầng 3 thiếu. Chưa đổi mức suy luận, chưa dùng agent phụ; commit local trên nhánh review, chưa push.

## H017 — 2026-12-21 — Xác minh Conda mới và xuất lockfile Windows

- Sau `16342b3`, tạo thành công môi trường riêng tại %TEMP%/gis-conda-verify với Python=3.12.16, GDAL=3.13.3, NumPy=2.5.4, pip và kênh conda-forge như recipe. Cache/log nằm riêng trong TEMP. Không thay Conda base, không nâng Conda và không sửa QGIS.
- Chạy `conda run --no-capture-output --prefix <prefix> python -B -X utf8 scripts/check.py --strict-runtime`: phiên bản khớp, driver/cầu nối NumPy-GDAL đạt, lint/format 59 file đạt, **74/74 test PASS, 0 skip**. Dev tools dùng .devtools hiện có, cùng CPython 3.12.
- Xuất environment.win-64.lock bằng conda list --explicit --md5: 71 gói đã cài, URL conda-forge, build và checksum cụ thể. Đây là lockfile Windows 64-bit của môi trường đã kiểm thử, không áp cho OS khác; chưa cài thêm bản thứ hai từ lockfile. Giữ môi trường/cache tạm để có thể kiểm tra lại.
- Cập nhật DEVELOPMENT, VALIDATION, README/context/chỉ mục/review để bỏ trạng thái môi trường chưa được xác minh. Giữ các báo cáo lịch sử; số liệu benchmark QGIS không được gọi là số liệu benchmark Conda. Mọi thay đổi chỉ local trên nhánh review, chưa push.
- Medium đủ cho phần đã hoàn tất. Đề nghị người dùng chuyển High trước đợt sửa phương pháp đo cô lập lỗi và mở rộng crosscheck affine: cần thống nhất ý nghĩa chỉ số, ca thất bại/thiếu record và kiểm tra tương thích đầu ra cũ. Chưa thực hiện thay đổi đó hoặc tự đổi thiết lập.
- Rà cuối: 238 link tài liệu hợp lệ; dữ liệu GIS/fixture/expected/output/template gốc không đổi, main vẫn a7735d7. Phát hiện docs/UML_GUIDE.md và docs/uml/ mới xuất hiện ngoài thay đổi của đợt này; giữ nguyên, không đưa vào commit.

## H018 — 2026-12-21 — Crosscheck affine xoay/xiên và metadata thiếu

- Người dùng xác nhận đã chuyển High; tiếp tục hai phần đã thống nhất, không tự đổi model hoặc giao agent phụ. Giữ các file UML ngoài phạm vi.
- Sửa tham chiếu resolution trong crosscheck_raster.py thành độ dài hai vector affine đầy đủ; extent vẫn bao bốn góc. Không dùng helper src để giữ phép đối chiếu độc lập. GeoTransform thiếu trả None, không dựng affine toàn 0; hệ số sai/không hữu hạn bị từ chối. Căn cứ: https://gdal.org/en/stable/tutorials/geotransforms_tut.html.
- Giữ chữ ký hàm/cờ/khóa và cột CSV cũ. Scalar resolution vẫn hỗ trợ cho pixel vuông; scalar không thể đại diện cả hai chiều khác nhau nên báo lệch. Hai phía cùng thiếu affine là khớp metadata thiếu, không phải dữ liệu có georeference hợp lệ. Markdown ghi mẫu/log thực tế, bỏ tuyên bố mặc định phủ đủ ba tầng.
- Thêm 3 test đo lường: 5 raster thật (north-up, xoay 90°, xiên, identity, thiếu affine) đối chiếu gdalinfo; cố tình sửa sai metadata để xác nhận bắt lệch; kiểm tra scalar/affine không hợp lệ. Không tạo sidecar vào dữ liệu gốc.
- Test mới 3/3 PASS; runner QGIS strict đạt **77/77 PASS, 0 skip**, lint/format 60 file PASS. Cập nhật context/chỉ mục T19; chưa chạy lại Conda sau thay đổi này. Commit local, chưa push; tiếp theo xử lý phép đo độ phủ benchmark.

## H019 — 2026-12-21 — Đo độ phủ benchmark thay tỷ lệ ghi cứng

- Sau `a07c3c3`, giữ tên khóa/cột crash_isolation_pct nhưng tính độ phủ tệp có record thấp nhất qua các lượt hoàn tất. Mẫu số được liệt kê độc lập từ đầu vào, đối chiếu manifest; nhiều layer không tăng số tệp và record ERROR vẫn tính là đã xử lý. Không dùng số đo này như recall QA/xác suất chống crash.
- Từ chối tập rỗng, manifest sai số tệp, tập đường dẫn đầu vào thay đổi trong lúc đo, record ngoài đầu vào và bộ đếm không khớp JSON/stdout. Thiếu record nhưng bộ đếm nhất quán cho tỷ lệ giảm. Worker lỗi vẫn ném lỗi/dừng phép đo; không công bố tỷ lệ giả cho lượt thất bại.
- Worker ghi JSON/HTML vào thư mục tạm mới rồi chuyển về tên output cũ khi hoàn tất, tránh nhận nhầm kết quả cũ. Giữ cờ, mặc định, chữ ký hàm, marker stdout, khóa JSON/CSV và nhãn cache cũ; Markdown giải thích nhãn cache chỉ là thứ tự, tỷ lệ là độ phủ tệp, RAM là MiB. Kiểm tra độ phủ nằm ngoài thời gian pipeline được đo.
- Thêm 7 test benchmark (tổng test đo lường 10): 100/50/0% theo tệp, layer/error, bộ đếm/đường dẫn sai, worker thực qua API cũ/mới, đầu ra cũ, worker lỗi, manifest/đầu vào thay đổi, tỷ lệ nhất quán JSON/CSV/MD. Không sửa pipeline ứng dụng hoặc fixture.
- Runner strict trên cả **QGIS và Conda: 84/84 PASS, 0 skip** mỗi môi trường; lint/format 60 file PASS. Đối chiếu AST chữ ký hàm script cũ với f503517 không đổi. Cập nhật tổng test/context và mô tả phương pháp tại VALIDATION.
- Còn giới hạn: không kiểm tra thay đổi nội dung khi giữ đường dẫn, không đo đủ layer/recall qua chỉ số độ phủ tệp, cache không được kiểm soát. Đang chuẩn bị chạy lại tải thật tuần tự; kết quả sẽ ghi riêng, không ghi đè baseline. Giữ file REQUIREMENTS/UML mới ngoài phạm vi; commit local, chưa push.

## H020 — 2026-12-21 — Kiểm chứng tải thật sau sửa phương pháp đo

- Sau `dda65b2`, chạy 12 lượt benchmark tuần tự trên đúng ba lô H016 và DEM thực, sau khi test/solver kết thúc. Ghi vào benchmark_workspace/measured_uiyz823x, không sinh lại fixture/lô cũ và không ghi đè báo cáo data. Tất cả lượt hoàn tất, độ phủ tệp tự đo 100%; cache/tiến trình nền ngoài tác vụ chưa được kiểm soát.
- Đối chiếu với output trước sửa: giữ nguyên tập khóa JSON tổng hợp/row/trial và header CSV; tổng tệp/record, số vector/raster/error/unsupported không đổi trong cả 12 lượt. 12 chữ ký hàm script đã đối chiếu ở H019. Không sửa logic ứng dụng GIS.
- Tạo JSON realistic mới và chạy lại crosscheck raster hiện có: R1/R2 đạt **14/14 tiêu chí**; hai nguồn raster Tầng 3 vẫn thiếu. Các ca xoay/xiên/thiếu affine và metadata sai được kiểm chứng riêng trong test H018. Không coi hai mẫu này là toàn bộ Tầng 3.
- Lưu docs/validation/2026-12-21-measurement.json cùng bảng mới trong VALIDATION.md; giữ bản chứng cứ H016. Cập nhật chỉ mục/context và trạng thái review. Không so thời gian H016 có tải nền với H020 để kết luận tăng tốc.
- Đợt High đã hoàn thành phần phương pháp đo và crosscheck được duyệt; không cần nâng thêm. Suite cuối trên QGIS và Conda mỗi môi trường **84/84 PASS, 0 skip** (H019); sau đó chỉ cập nhật bằng chứng/tài liệu, không sửa code để cần chạy lại suite. Commit local trên nhánh review, chưa push; giữ nguyên REQUIREMENTS/UML ngoài phạm vi.
- Rà cuối: 216 link nội bộ trong tài liệu được theo dõi hợp lệ (không kiểm tra file mới ngoài phạm vi); JSON bằng chứng đủ 12 lượt. Không có diff src/dữ liệu/fixture/template so với f503517; main vẫn a7735d7. Sửa số test trong lượt rà tài liệu trước khi commit, không thay kết quả test lịch sử.

## H021 — 2026-12-21 — Giới hạn mảng NumPy khi kiểm tra raster lớn

- Người dùng yêu cầu tiếp tục ở High. Sau `c34d458`, rà giới hạn RAM và lưu bản checker trước sửa cùng snapshot pipeline trong workspace mới `benchmark_workspace/raster_obvlk59d`. Không sửa fixture, báo cáo cũ hoặc tài liệu REQUIREMENTS/UML ngoài phạm vi.
- `src/quality/raster.py` đọc band 1 bằng cửa sổ tối đa 512×512, tổng hợp số đếm NoData và cực trị rồi phát RR03/RR04 một lần cho toàn ảnh. Giữ cách nhận diện NoData/NaN, thứ tự/nội dung check, ngưỡng chưa làm tròn, API/CLI/schema; helper `_check_pixels` cũ vẫn nhận mảng. Không đổi cache GDAL của người gọi; giới hạn mảng NumPy không phải giới hạn toàn bộ RAM tiến trình.
- Thêm 6 test trong `tests/test_raster_windows.py`: phủ biên đúng một lần, kích thước cửa sổ, kiểu pixel, ngưỡng và cực trị toàn ảnh, lỗi đọc sau cửa sổ đầu, GeoTIFF tiled/striped và chỉ dùng band 1. Lỗi đọc không trả thành công một phần. Tham chiếu API đọc cửa sổ: https://gdal.org/en/stable/api/python/raster_api.html#osgeo.gdal.Band.ReadAsArray.
- Đối chiếu độc lập với code trước sửa: **216 trường hợp pixel**, **66 record/4 bộ dữ liệu** giống nhau sau bỏ duy nhất `batch_summary.generated_at`; **9 chữ ký phương thức cũ không đổi**. Snapshot gồm tests/test_data, tests/batch_test_data, tests/qa_raster_data và data/03_error_cases.
- `scripts/check.py --strict-runtime` trên **QGIS và Conda: 90/90 PASS, 0 skip** mỗi môi trường; lint PASS, format **61 file PASS**. Cảnh báo GDAL từ fixture lỗi có chủ đích. Cập nhật README/context/chỉ mục T20 và trạng thái review; không đổi số liệu lịch sử.
- Đã đo riêng QA cũ/mới bằng tiến trình mới trên 5 mẫu × 3 lượt × 2 cách, cùng cache GDAL 64 MiB. Toàn bộ kết quả QA khớp; số đo/giới hạn chi tiết sẽ chốt trong đợt bằng chứng tiếp theo. High đủ, không đổi model hoặc giao agent phụ. Commit local trên nhánh review, chưa push.

## H022 — 2026-12-21 — Lưu bằng chứng RAM raster và giới hạn phép đo

- Sau `bdfd6e3`, đo thêm 12 lượt cũ/mới trên raster tổng hợp 8192² và DEM Hà Tu với cache GDAL mặc định, tiến trình mới mỗi lượt. Cùng 30 lượt cache 64 MiB ở H021, tổng **42 lượt**, kết quả QA giống nhau trên từng mẫu. Không chạy unit test/solver đồng thời đợt bổ sung; không khẳng định kiểm soát tải nền hoặc cache hệ điều hành.
- Peak lớn nhất 3 lượt trên 8192²: cache 64 MiB giảm **760.85→133.59 MiB (82.44%)**; cache mặc định giảm **953.62→338.53 MiB (64.50%)**. DEM thật với cache mặc định giảm **135.25→88.87 MiB (34.29%)**. Đây là QA riêng, peak toàn worker, không phải peak toàn pipeline hoặc giới hạn cho mọi driver.
- Lưu `docs/validation/2026-12-21-raster-memory.json`: 42 số đo, phương pháp/dữ liệu/cache/runtime, kết quả QA chung, đối chiếu 216 ca pixel/66 record, kết quả runner. Thêm bảng và giới hạn vào VALIDATION, cập nhật chỉ mục/context; giữ chứng cứ H016/H020 và fixture/báo cáo gốc.
- Ghi rõ đánh đổi thời gian: mẫu striped 4096² có trung vị 0.3677→0.3897 giây trong lượt này; chưa kết luận tăng tốc tổng quát. Cache 64 MiB chỉ đặt trong worker thử, ứng dụng không thay cấu hình GDAL của người dùng. Các script/snapshot/raster thử ở workspace Git ignore, suite không phụ thuộc chúng.
- Chỉ sửa bằng chứng/tài liệu sau runner H021 nên không chạy lại suite không đổi. Tiếp tục High, commit local riêng trên review/reorganize-code, chưa push. Giữ các file REQUIREMENTS/TEST_SCENARIO/UML mới ngoài phạm vi; còn thiếu nguồn Tầng 3 và quy trình benchmark cache hệ điều hành được kiểm soát.
- Rà cuối: **222 link nội bộ hợp lệ** trong tài liệu được theo dõi; 42 hàng số đo/7 bảng tổng hợp nhất quán; `git diff --check` đạt. Dữ liệu/fixture/expected/output/template không đổi so với c34d458; main vẫn a7735d7.

## H023 — 2026-12-21 — Tái tạo môi trường trực tiếp từ lockfile

- Người dùng duyệt bước 1 (kiểm chứng lockfile) và bước 2 (rà cuối nhánh). Tạo prefix mới `%TEMP%/gis-lock-8dbce709` bằng Conda 4.14.0: `conda create --offline --yes --prefix <new-prefix> --file environment.win-64.lock`, dùng cache riêng có sẵn `%TEMP%/gis-conda-cache`. Lệnh hoàn tất, không sửa base/QGIS hoặc prefix recipe trước đó.
- Xuất danh sách bằng `conda list --prefix <new-prefix> --explicit --md5`, đối chiếu đủ **71/71 URL/build/checksum giống lockfile**. Python 3.12.16, GDAL 3.13.3, NumPy 2.5.4; xác minh Python/osgeo/NumPy được nạp từ prefix mới.
- Chạy `scripts/check.py --strict-runtime` qua `conda run` của prefix mới: **90/90 PASS, 0 skip**, lint PASS, format **61 file PASS**, exit 0. Cảnh báo GDAL từ fixture lỗi chủ đích. Dùng lại .devtools đã ghim, được runner kiểm phiên bản; chưa cài lại dependency dev hoặc kiểm tra URL tải từ mạng.
- Lưu `docs/validation/2026-12-21-lock.json`, cập nhật DEVELOPMENT/VALIDATION/context, phân biệt recipe H017 và lock H023. Log/export nằm trong TEMP/benchmark_workspace; lockfile và code ứng dụng không đổi. Commit local riêng cho bước 1, chưa push; tiếp tục bước 2.

## H024 — 2026-12-21 — Rà cuối nhánh và chốt hướng dẫn review

- Sau `d91b3e7`, rà danh sách diff tới 22 commit/99 đường dẫn so với main a7735d7. Đối chiếu AST các module cũ với implementation mới: **84 chữ ký (40 src + 44 script)** không đổi tham số/default/annotation/decorator; **41 thân test gốc** giữ nguyên AST. CLI parser giữ flags/dest/required/default/choices/nargs/help; test H023 xác minh các entrypoint và exit code 0/1/2.
- Xuất snapshot mã nguồn main vào workspace thử, chạy main và nhánh hiện tại trong hai tiến trình của Conda từ lockfile. Thêm package marker rỗng chỉ trong snapshot để tránh import nhầm src hiện tại; xác minh đường dẫn module. Đọc cùng 4 bộ dữ liệu, tắt PAM khi so sánh, không sửa đầu vào.
- So **66 record**, bỏ duy nhất generated_at: số tệp/bản ghi và khóa dict giữ nguyên. **15 khác biệt** thuộc sửa QA đã duyệt: 4 check RV04 cho thiếu cột, 4 bộ đếm vector/error liên quan, 7 thông báo NoData/georeference; không có khác biệt chưa giải thích trong các mẫu này. Không yêu cầu đầu ra hiện tại giống main trước sửa lỗi; ca biên khác được regression test riêng.
- Rà lại factory record, CRS/affine, batch/QA, adapter, generator, runner và diff test/format. Dữ liệu GIS/fixture/expected/output/ground truth/template không đổi; dưới data chỉ thêm hai file hướng dẫn/context, 5 bytecode cũ được bỏ khỏi Git có chủ đích. Hai commit đầu trước khi tạo HISTORY đã được ghi hồi tố tại H001/H002; các đợt sau có HISTORY cùng commit.
- Lưu `docs/validation/2026-12-21-review.json`, cập nhật REORGANIZATION với nhóm commit, bằng chứng và giới hạn; cập nhật chỉ mục/context/review. Ghi giới hạn Markdown crosscheck vector dùng log path mặc định khi override cấu hình, nguồn Tầng 3 thiếu và phép đo cache OS chưa kiểm soát.
- Không sửa code ứng dụng hoặc test trong đợt này; dùng kết quả runner strict 90/90 của H023, không lặp suite không đổi. Không sửa/stage các tài liệu REQUIREMENTS/TEST_EXECUTION_REPORT/TEST_SCENARIO/TEST_TRACEABILITY/UML mới ngoài phạm vi. Hoàn thành hai bước được duyệt ở High; commit local riêng, không merge/push, main giữ nguyên.
- Rà cuối: **233 link nội bộ hợp lệ**, JSON bằng chứng khớp 71 gói/84 chữ ký/66 record/15 khác biệt; `git diff --check main` đạt. Log redirect PowerShell là UTF-16, đã đọc theo BOM sau lỗi đọc UTF-8 ban đầu; lỗi đọc log không ảnh hưởng quá trình tạo môi trường/test đã thành công.
## H025 — 2026-12-21 — Chốt requirements, tài liệu kiểm thử và UML

- Tiếp tục phần người dùng đã pause; rà và đưa vào Git REQUIREMENTS, TEST_SCENARIO, TEST_EXECUTION_REPORT, TEST_TRACEABILITY, UML_GUIDE và 8 cặp PUML/SVG. Rà tài liệu theo ab2f489; giữ kết quả nghiệm thu thuộc snapshot 4c6ae98, không gộp với 90 unit test hay benchmark.
- Lưu 64 tệp trong docs/validation/acceptance_20261221: 62 bản sao nguyên byte của runner/EVIDENCE/JSON/HTML/log/manifest, ARCHIVE.json ghi hash và README hướng dẫn tái lập. Không đưa nguồn GIS hoặc snapshot trùng code vào Git. Script lưu trữ có tác động khi import và exit 0 chưa đủ kết luận PASS; giới hạn được ghi rõ.
- Xác minh 53 hash nguồn, 26 tệp snapshot (so commit sau chuẩn hóa newline), 12 lượt CLI exit 0 và manifest trước/sau khớp; 10 nhóm/73 đối chiếu đạt, 2 lượt chỉ chẩn đoán. Đây là rà bằng chứng có sẵn, không chạy lại ứng dụng. Nguồn nghiệm thu tồn tại ở hai thư mục cùng cấp repository, vẫn cần cấp riêng khi clone; không sửa kết luận thiếu đường dẫn nguồn của các lượt lịch sử.
- Cập nhật README, chỉ mục/context, VALIDATION, CODE_REVIEW và REORGANIZATION để phân biệt phạm vi từng đợt; thêm docs/CONTEXT.md giúp đọc đúng tài liệu. Sửa sơ đồ đọc raster theo cửa sổ, runtime/lockfile, luồng QA và nhãn CLI. Sinh SVG bằng PlantUML 1.2024.3/Java 21.0.10/Smetana, kiểm tra hình hiển thị.
- Kiểm chứng: 8 cặp UML/XML hợp lệ, 38 JSON nghiêm ngặt, 287 link file nội bộ hợp lệ, 62 hash bản sao khớp. .gitattributes giữ byte EVIDENCE/results qua commit/checkout. Kiểm tra diff/staged trước commit; không đổi src/scripts/tests/schemas, CLI/interface hay fixture, không cần chạy lại suite không đổi.
- Hash của 62 bản sao trong staging khớp manifest; giữ khoảng trắng HTML sinh tự động gốc và miễn kiểm tra whitespace riêng các HTML lưu trữ này. Các tài liệu/code khác vẫn được kiểm tra whitespace.
- Commit local trên review/reorganize-code, mốc trước ab2f489; chưa push/merge. Giới hạn còn lại: TC09 chưa chạy trong lô nghiệm thu, OGR/GDAL dùng chung thư viện, benchmark chưa cô lập cache/tải nền; xác minh lock H023 chỉ offline.

## H026 — 2026-12-21 — Chuẩn bị push nhánh review lên GitHub

- Người dùng yêu cầu push, thay thế giới hạn chỉ commit local trước đó. Kiểm tra working tree sạch tại e722f54, nhánh hiện hành review/reorganize-code, main vẫn a7735d7.
- Remote origin: `origin` trên GitHub (tra bằng `git remote -v`). Phạm vi được duyệt: push nhánh review/reorganize-code và đặt upstream; không force-push, không merge hoặc push main.
- Ghi lịch sử trước khi thực hiện `git push -u origin review/reorganize-code`; kết quả push sẽ được đối chiếu bằng mã HEAD trên remote và báo lại trong phiên làm việc. Không thay đổi code nên không chạy lại test.

## H027 — 2026-12-21 — Push bị GitHub từ chối quyền ghi

- Sau commit 3be8f68, chạy `git push -u origin review/reorganize-code`; GitHub trả HTTP 403, permission denied cho tài khoản đang xác thực trên repository đích.
- Push chưa thành công; giữ nguyên remote, tài khoản và main, không thử force-push. Cần cấp quyền ghi cho tài khoản hiện tại hoặc xác thực bằng tài khoản có quyền rồi thử lại. Mã nguồn và tài liệu vẫn đầy đủ trên nhánh local; không chạy lại test cho thay đổi nhật ký.

## H028 — 2026-12-21 — Bỏ đường dẫn máy và thông tin cá nhân

- Người dùng chốt chỉ bỏ đường dẫn máy/thông tin cá nhân. Khôi phục đầy đủ metadata GIS và thông tin nghiệm thu đã tạm lược trong bước chuẩn bị; không bỏ báo cáo, runner, hash nguồn, actual/expected hay dữ liệu GIS. Không áp dụng danh sách bỏ theo dõi báo cáo đã chuẩn bị trước khi làm rõ phạm vi.
- Đổi tiền tố đường dẫn máy trong bằng chứng JSON/HTML/log sang đường dẫn tính từ gốc repository, gói cùng cấp dùng ../; vị trí runtime/thư mục tạm dùng ký hiệu ${QGIS_BIN}/${TEMP}. Lệnh hướng dẫn tìm runtime qua Get-Command/PATH; cấu hình MCP dùng tên executable qua PATH. Xóa tên cá nhân/tài khoản trong phần mô tả có liên quan; remote thật giữ nguyên.
- ARCHIVE.json giữ hash 62 bản trước xử lý và tính hash 62 bản hiện tại; README/context/báo cáo ghi rõ các bản sửa đường dẫn không còn nguyên byte. Đối chiếu cấu trúc JSON và nội dung HTML/log sau ánh xạ đường dẫn: metadata, hash nguồn, kết quả và 73 phép so giữ nguyên; runner không đổi byte.
- Sửa đường dẫn GPS destination trong 9 project QGIS nén; xóa saveUser/saveUserFull và tên tác giả cá nhân trong 12 project QGIS. Các phần XML khác giữ nguyên. Bỏ đường dẫn form/home và tên tài khoản trong metadata/log mẫu lịch sử. Xóa creator/lastModifiedBy trong 4 DOCX; tất cả ZIP member khác giữ nguyên byte. Không có LibreOffice/render runtime khả dụng trong phiên nên chưa kiểm tra hiển thị DOCX; nội dung, style, hình và cấu trúc tài liệu được đối chiếu byte thay vì tuyên bố đã render.
- Bỏ theo dõi một file khóa Word có tên tài khoản, giữ bản local và thêm ignore. Không sửa src/scripts/schemas hoặc Python test; không chạy lại suite không đổi. Kiểm JSON/hash, XML/ZIP, đường dẫn và diff trước commit. Các thay đổi chỉ nằm trên nhánh review/reorganize-code, mốc trước c181e85; chưa push.
- Chưa viết lại lịch sử Git: các commit cũ và thông tin tác giả commit vẫn tồn tại. Đợt này làm sạch nội dung hiện tại, không tuyên bố đã loại thông tin khỏi toàn bộ lịch sử hoặc các bản sao ngoài repository.

## H029 — 2026-12-21 — Thử push lại theo yêu cầu

- Kiểm tra working tree sạch tại 7620005, nhánh review/reorganize-code và remote origin; chạy lại `git push -u origin review/reorganize-code` theo yêu cầu người dùng.
- GitHub tiếp tục trả HTTP 403: tài khoản đang xác thực chưa có quyền ghi vào repository đích. Push thất bại; không force-push, không sửa tài khoản, remote hoặc main. Cần cấp quyền ghi hoặc xác thực bằng tài khoản được cấp quyền trước lần thử tiếp theo.
- Ghi kết quả vào HISTORY và commit local; không đổi code nên không chạy lại test.

## H030 — 2026-12-21 — Push nhánh review lên GitHub thành công

- Theo yêu cầu thử lại, kiểm tra working tree sạch tại 4f4669f rồi chạy `git push -u origin review/reorganize-code`. Lệnh hoàn tất với exit 0; GitHub tạo nhánh review/reorganize-code và Git thiết lập upstream origin/review/reorganize-code.
- Không force-push, không merge và không push main. Lịch sử nhánh được giữ nguyên; lần xử lý thông tin cá nhân H028 chỉ làm sạch nội dung hiện tại, không viết lại các commit cũ.
- Bổ sung nhật ký này bằng commit riêng và đẩy tiếp lên cùng nhánh; kiểm tra mã HEAD remote sau push. Không thay đổi code nên không chạy lại test.
