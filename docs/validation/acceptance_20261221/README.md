# Bằng chứng nghiệm thu snapshot 4c6ae98

Bản lưu của lượt chạy 21/12/2026, được rà và đưa vào Git ở H025. Không phải lượt chạy lại trên HEAD mới. H028 chỉ thay đường dẫn máy bằng đường dẫn tương đối hoặc biến vị trí; giữ runtime, 26 hash snapshot, 53 hash nguồn, tham số lệnh, metadata GIS và kết quả từng ca trong [EVIDENCE.json](EVIDENCE.json). [ARCHIVE.json](ARCHIVE.json) ghi cả hash 62 bản gốc trước xử lý và hash của 62 bản hiện tại; các bản đã sửa đường dẫn không còn nguyên byte so với bản gốc.

Đường dẫn trong bằng chứng tính từ gốc repository; `../` trỏ đến các gói nguồn cùng cấp. `${QGIS_BIN}` chỉ thư mục bin của runtime QGIS, `${TEMP}` chỉ thư mục tạm của hệ điều hành; đây là ký hiệu trong bằng chứng, cần ánh xạ sang vị trí thật khi tái lập. Hash nguồn vẫn thuộc dữ liệu của lượt chạy gốc, không được tính lại để che thay đổi đầu vào. Các ví dụ lệnh bên dưới tìm runtime qua PATH.

- [Báo cáo](../../TEST_EXECUTION_REPORT.md) tóm tắt 12 lượt CLI: 10 nhóm đạt với 73 phép đối chiếu, 2 lượt chỉ chẩn đoán ngoài năng lực đã cam kết.
- `results/<case>.json/.html/.log` là đầu ra thực tế. `results/<case>.before.json/.after.json` là danh mục/hash của bản sao đầu vào. Xem [thư mục kết quả](results/) theo đúng case; không cần nạp toàn bộ để sửa code.
- [run_acceptance.py](run_acceptance.py) là mã kiểm thử gốc được lưu nguyên byte để truy vết. Script này không thuộc suite unit test hay API của ứng dụng; không import vì có thao tác chạy ở cấp module.
- Không đóng gói nguồn GIS hoặc snapshot code lặp lại: dựng snapshot từ commit đã ghi và cung cấp đúng hai gói ngoài repo `../ha_tu_gis_pilot_v1/`, `../gis_mo_than_viet_nam_v2/`. Các hash nguồn cho phép đối chiếu phiên bản. Có thư mục cùng tên chưa đủ để kết luận đúng dữ liệu.

H025 đã kiểm tra lại: 53 tệp nguồn còn đúng hash, 26 tệp snapshot đúng hash và khớp nội dung commit gốc sau chuẩn hóa newline; 12 JSON khớp summary, HTML tồn tại, manifest trước/sau trùng nhau và bản sao đầu vào đúng hash; 73 cặp actual/expected và cờ PASS nhất quán. Không diễn giải thành một phép kiểm chứng độc lập mới về độ đúng của mọi oracle.

## Tạo một lượt mới

Chạy tại gốc repo với Python GIS 3.12 và nguồn ngoài repo đã chuẩn bị. Script yêu cầu `src/` và `schemas/` không có thay đổi chưa commit, sao snapshot từ checkout, chỉ ghi vào thư mục lượt mới. Thư mục đích phải mới và rỗng. Không chạy trỏ về thư mục bằng chứng này.

```powershell
$ErrorActionPreference = 'Stop'
$env:HATU_GIT_EXE = (Get-Command git).Source
$taskRun = Join-Path $env:TEMP ('HaTuGis_acceptance_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $taskRun | Out-Null
& (Get-Command python-qgis-ltr.bat -ErrorAction Stop).Source -B -X utf8 docs/validation/acceptance_20261221/run_acceptance.py (Get-Location).Path $taskRun
if ($LASTEXITCODE -ne 0) { throw 'Lượt kiểm thử không hoàn tất; đọc log và dữ liệu đã sinh' }
```

**Mã thoát 0 của script lưu trữ chưa phải cổng nghiệm thu:** script có thể ghi `pass=false` mà vẫn kết thúc bình thường. Phải kiểm từng `cases.*.pass`, `checks.*.pass`, `exit`, `unchanged`, `html_exists` và `source_files_unchanged` trong EVIDENCE của lượt mới. Hai ca `diagnostic_only` không có tiêu chí PASS. Nếu thiếu nguồn/môi trường thì ghi BLOCKED; không dùng bằng chứng cũ thay cho lượt chạy mới.
# Bảo toàn byte khi checkout

`.gitattributes` tắt chuyển đổi newline cho EVIDENCE.json và results để hash trong `files_sha256` giữ nguyên khi checkout. `original_files_sha256` mô tả byte trước khi xử lý đường dẫn ở H028; không dùng chúng để kiểm các bản đã thay đường dẫn.
