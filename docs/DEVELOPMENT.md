# Môi trường và lệnh kiểm tra

Mốc xác minh 2026-12-21: [runtime.json](../runtime.json) ghi Python 3.12.16, GDAL 3.13.3, NumPy 2.5.4 từ QGIS 3.44.16 trên Windows. [requirements-dev.txt](../requirements-dev.txt) ghim công cụ phát triển và dependency; không cài lại GDAL/NumPy vào QGIS.

## Thiết lập bằng runtime QGIS hiện có

Chạy tại gốc repository, trong shell có thư mục bin của QGIS trên PATH. Dùng Get-Command để tìm file batch theo cài đặt của máy; file batch thiết lập DLL/PATH trước khi chạy Python. Nếu không tìm thấy, cấu hình PATH của phiên shell hoặc dùng môi trường Conda ở dưới; không ghi đường dẫn cài đặt cá nhân vào repository.

```powershell
& (Get-Command python-qgis-ltr.bat -ErrorAction Stop).Source -B -X utf8 -m pip install --target .devtools -r requirements-dev.txt
& (Get-Command python-qgis-ltr.bat -ErrorAction Stop).Source -B -X utf8 scripts/check.py --strict-runtime
```

`.devtools/` chỉ nằm trong máy, được Git ignore. Dùng cùng Python GIS để cài và chạy vì một dependency có extension theo phiên bản Python. Công cụ kiểm tra tự tìm `.devtools`, không yêu cầu thêm vào PATH hoặc sửa môi trường toàn cục. Khi cập nhật phiên bản đã ghim, dùng thư mục công cụ mới hoặc cập nhật có chủ đích; không trộn nhiều phiên bản.

Cấu hình tùy chọn `.agents/mcp_config.json` gọi `notebooklm-mcp` qua PATH; môi trường khởi chạy MCP phải có executable này. Không lưu đường dẫn thư mục người dùng trong cấu hình được commit.

## Recipe Conda cho máy khác

[environment.yml](../environment.yml) ghim phiên bản theo runtime đã đo. Ngày 2026-12-21 đã tạo môi trường Conda mới với đúng dependency/channel trong recipe và chạy **74/74 test PASS, 0 skip**, lint/format đạt. [environment.win-64.lock](../environment.win-64.lock) ghi chính xác 71 gói/build/URL đã cài cho Windows 64-bit; dependency dev tiếp tục ghim riêng trong requirements-dev.txt. GDAL khuyến nghị gói Conda có sẵn khi cài trên Windows; Python binding phải phù hợp với thư viện GDAL native. [Tài liệu GDAL](https://gdal.org/en/stable/api/python/python_bindings.html).

```powershell
conda env create -f environment.yml
conda activate gis_env
python -B -m pip install --target .devtools -r requirements-dev.txt
python -B -X utf8 scripts/check.py --strict-runtime
```

Để dùng đúng build đã kiểm chứng trên Windows 64-bit:

```powershell
conda create --name gis_env --file environment.win-64.lock
conda activate gis_env
python -B -m pip install --target .devtools -r requirements-dev.txt
python -B -X utf8 scripts/check.py --strict-runtime
```

Chọn một trong hai cách tạo môi trường; không tạo đè môi trường đã tồn tại. H023 đã tạo prefix mới trực tiếp từ lockfile ở chế độ offline, dùng cache gói local: **71/71 URL/build/checksum khớp**, runner strict **90/90 PASS, 0 skip**, lint/format 61 file đạt. [Bằng chứng tái lập](validation/2026-12-21-lock.json) ghi môi trường và lệnh chạy. Không dùng lockfile Windows cho Linux/macOS; các nền tảng đó cần giải recipe và kiểm thử riêng.

Đợt xác minh dùng Conda 4.14.0, prefix tạm `%TEMP%/gis-conda-verify`, cache riêng `%TEMP%/gis-conda-cache`; không sửa base/QGIS. Chạy qua `conda run --no-capture-output --prefix <prefix> python -B -X utf8 scripts/check.py --strict-runtime`. Công cụ dev dùng thư mục .devtools đã ghim cùng CPython 3.12. Môi trường tạm còn giữ để có thể kiểm tra lại; không thuộc Git. H023 dùng thêm prefix mới `%TEMP%/gis-lock-8dbce709`, cùng cache và .devtools đã ghim; Python/osgeo/NumPy đều được nạp từ prefix mới. Kiểm chứng offline không xác nhận khả năng tải URL từ mạng trong tương lai.

Chỉ coi môi trường mới đã tái lập khi lệnh kiểm tra hoàn tất. Nếu solver không có đúng phiên bản/build, giữ nguyên baseline, ghi nhận lỗi môi trường; không tự hạ phiên bản rồi coi là kết quả tương đương. CLI ứng dụng không cần Ruff/jsonschema khi chỉ xử lý GIS.

## Một lệnh kiểm tra

```powershell
python -B -X utf8 scripts/check.py
python -B -X utf8 scripts/check.py --stage environment --strict-runtime
python -B -X utf8 scripts/check.py --stage lint
python -B -X utf8 scripts/check.py --stage tests
```

Mặc định: kiểm tra công cụ đã ghim → driver GIS/cầu nối NumPy → lint → format ở chế độ check → unit test. Test rỗng, lỗi, hoặc skip đều làm lệnh trả mã khác 0. Không tự sinh fixture hoặc sửa format. Runner chạy từ thư mục khác vẫn tìm repo theo vị trí file; lệnh CLI ứng dụng cũ không thay đổi.

`--strict-runtime` yêu cầu đúng ba phiên bản trong runtime.json. Không có cờ này, khác phiên bản được báo rõ nhưng vẫn cho chạy kiểm thử; chưa được coi là trùng môi trường baseline.

## Dọn format có chủ đích

Trên Windows sau khi cài local:

```powershell
.devtools/bin/ruff.exe check src scripts tests
.devtools/bin/ruff.exe format src scripts tests
```

[pyproject.toml](../pyproject.toml) chọn nhóm lỗi cú pháp/import/tên biến và định dạng 100 ký tự; một số chuỗi thông báo dài được giữ nguyên. Ruff chỉ quét code, không quét dữ liệu GIS hoặc báo cáo cũ. E402 được bỏ qua có giới hạn cho bootstrap đường dẫn cũ. [Cấu hình Ruff](https://docs.astral.sh/ruff/configuration/).

Không chạy generator/benchmark như bước mặc định. Chọn kiểm tra phù hợp, cập nhật [HISTORY.md](../HISTORY.md), rồi commit local theo từng phần; chưa push.
