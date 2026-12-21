# HaTuGis · Kịch bản kiểm thử trên dữ liệu đã thu thập

**Mục tiêu:** nghiệm thu trích xuất metadata và QA sơ bộ trên phần mềm dự án, dùng [FR/NFR](REQUIREMENTS.md) làm chuẩn; không chấm phần mềm bằng kết quả của QGIS/GDAL. Kết quả tham chiếu dưới đây là đáp án; phiếu cuối là mẫu trống cho lượt mới. Lượt đã chạy trên snapshot `4c6ae98` nằm trong [báo cáo thực thi](TEST_EXECUTION_REPORT.md).

**Ngày lập:** 21/12/2026. HEAD lúc rà dữ liệu: `c34d458ae1efaaf3b3df51433603ee782feff872`; có sửa local ở raster QA và test mới. Trước khi thực thi, chọn **một phiên bản cố định**. Nếu dùng working tree, lưu diff của mã và danh mục/hash tệp mới liên quan; không gắn kết quả chỉ với HEAD nếu nội dung chạy khác commit. Không reset hoặc sửa checkout.

## 1. Bộ dữ liệu

S1/S2 là hai thư mục cạnh `code/` dưới `ha_tu_gis_index/`; các đường dẫn sau tên S1/S2 tính từ gốc từng gói. S3 tính từ repository `code/`. Hai gói ngoài repo không được đóng gói trong commit tài liệu; thiếu chúng thì đánh dấu BLOCKED cho ca tương ứng.

| ID nguồn | Vị trí | Vai trò và lưu ý |
| --- | --- | --- |
| S1 | [Hà Tu v1](../../ha_tu_gis_pilot_v1/README.md) | Mẫu tổng hợp có đáp án; mô phỏng trên nền DSM; dữ liệu công khai như DSM, WorldCover, OSM, hồ sơ lịch sử. Không coi lớp mô phỏng là số đo hiện trường. |
| S2 | [GIS mỏ than Việt Nam v2](../../gis_mo_than_viet_nam_v2/README.md) | Cao Sơn, Khánh Hòa, Na Dương; vector số hóa từ hồ sơ, raster/OSM đã trích và ca đảo trục/NoData. Xem bảng đối chiếu trường/band và nhật ký nguồn trong gói. Cao Sơn để riêng cho lần chạy kiểm định sau khi chốt mã. |
| S3 | [OpenPit Realistic](../data/02_realistic_openpit/docs/provenance.csv) và [21 ca QA](../data/04_expected_results/expected_qa_findings.csv) | Mẫu của dự án và đáp án ca chủ đích. Kiểm tra tên DEM: manifest dùng tên `dem_ha_tu.tif`, nhưng thư mục hiện có `raster/mo_ha_tu.tiff`. Không mặc định hai tên là cùng tệp nếu chưa đối chiếu nguồn/hash. |
| S4 | [Bằng chứng đã lưu](VALIDATION.md) | Chỉ dùng để định hướng đối chiếu. Không thay lượt thực thi mới, không đưa báo cáo hoặc đáp án vào thư mục quét. |

**Quy tắc chuẩn bị:** sao chép vào thư mục thử mới, giữ đủ thành phần Shapefile cùng stem (`.shp/.shx/.dbf/.prj/.cpg` nếu có); ngoại lệ mẫu cố ý thiếu phải giữ như gốc. Đầu vào và kết quả tách riêng. Tắt GDAL PAM cho lượt thử bảo toàn nguồn, ghi rõ điều này và kiểm hash/tệp phát sinh trên bản sao trước/sau. Lô pha trộn nhiều nguồn không dùng một nhãn `--provenance` cho cả lô; lưu provenance theo tệp trong manifest ngoài thư mục quét.

## 2. Lượt đầu: ba ca ưu tiên

| Ca / truy vết | Đầu vào và thao tác | Kết quả mong đợi |
| --- | --- | --- |
| TC-01 · FR-01/02/04/07 | S1 `data/01_synthetic/valid/sample_layers.gpkg`, chạy riêng. | 1 tệp, 2 record, 0 ERROR; `test_points` 2 điểm, `test_lines` 1 đường, cả hai EPSG:3405. Trong thứ tự (min E, min N, max E, max N), extent lần lượt [722100, 2324100, 722200, 2324100] và [722100, 2324100, 722300, 2324300]. So theo tên lớp, không theo thứ tự record. |
| TC-02 · FR-03/06 | S3 `raster_errors/r_partial_nodata.tif` trong `data/03_error_cases`, chạy riêng. | 20 × 20; band 1 NoData = −9999, 100/400 pixel thiếu (25%); min/max hợp lệ 150,1253/300 khi làm tròn bốn chữ số; RR03 = INFO, không có ERROR cho ca này. Dùng mảng raster tham chiếu để kiểm tỷ lệ; không đòi trường tỷ lệ riêng trong JSON batch. Mẫu gốc không có số 0 hợp lệ: chạy thêm TC-04 mới kiểm được điều đó. |
| TC-03 · FR-07/08/09, NFR-02 | Trong cùng một thư mục, chép lần lượt raster sạch, raster hỏng, raster NoData một phần của S3, đặt tên `01_clean.tif`, `02_corrupt.tif`, `03_partial.tif`. Xuất JSON và HTML. | JSON có 3 tệp/3 record; 2 raster, 1 error; bản ghi `02_corrupt.tif` có B01/ERROR; `03_partial.tif` vẫn có mặt và có RR03/INFO. CLI trả 0 nếu ghi báo cáo thành công; HTML có đủ ba tệp. |

### Lệnh chạy TC-01–TC-03 trên Windows

Chạy từ gốc `code`. Script dưới đây **chỉ là kịch bản để người kiểm thử chạy**; chưa thực thi CLI trong lần lập tài liệu này. Không cần chạy bộ sinh fixture của repo.

```powershell
$ErrorActionPreference = 'Stop'
$repo = (Get-Location).Path
$root = Split-Path -Parent $repo
$py = (Get-Command python-qgis-ltr.bat -ErrorAction Stop).Source
$run = Join-Path $env:TEMP ('HaTuGis_acceptance_' + [guid]::NewGuid().ToString('N'))
$inputs = Join-Path $run 'inputs'
$out = Join-Path $run 'results'
$err = Join-Path $repo 'data\03_error_cases'
$pilot = Join-Path $root 'ha_tu_gis_pilot_v1\data\01_synthetic\valid'
if (-not (Test-Path -LiteralPath $py)) { throw 'BLOCKED: thiếu runtime QGIS' }
if (-not (Test-Path -LiteralPath (Join-Path $pilot 'sample_layers.gpkg'))) { throw 'BLOCKED: thiếu nguồn TC-01' }
$env:GDAL_PAM_ENABLED = 'NO'

New-Item -ItemType Directory -Path $run,$inputs,$out | Out-Null
foreach ($case in 'TC01','TC02','TC03') {
    New-Item -ItemType Directory -Path (Join-Path $inputs $case) | Out-Null
}
Copy-Item -LiteralPath (Join-Path $pilot 'sample_layers.gpkg') -Destination (Join-Path $inputs 'TC01')
Copy-Item -LiteralPath (Join-Path $err 'raster_errors\r_partial_nodata.tif') -Destination (Join-Path $inputs 'TC02')
Copy-Item -LiteralPath (Join-Path $err 'raster_errors\r_clean_dem.tif') -Destination (Join-Path $inputs 'TC03\01_clean.tif')
Copy-Item -LiteralPath (Join-Path $err 'system_errors\s_corrupt_raster.tif') -Destination (Join-Path $inputs 'TC03\02_corrupt.tif')
Copy-Item -LiteralPath (Join-Path $err 'raster_errors\r_partial_nodata.tif') -Destination (Join-Path $inputs 'TC03\03_partial.tif')

function Save-Manifest($path) {
    Get-ChildItem -LiteralPath $inputs -File -Recurse -Force |
      Sort-Object FullName | Get-FileHash -Algorithm SHA256 |
      Select-Object Path,Hash | Export-Csv -LiteralPath $path -NoTypeInformation -Encoding UTF8
}
Save-Manifest (Join-Path $out 'input_before.csv')
git rev-parse HEAD | Set-Content -LiteralPath (Join-Path $out 'commit.txt')
git status --short | Set-Content -LiteralPath (Join-Path $out 'worktree.txt')
git diff HEAD -- src tests | Set-Content -LiteralPath (Join-Path $out 'tracked_changes.patch') -Encoding UTF8
& $py -B -X utf8 -c 'import sys,numpy; from osgeo import gdal; print(sys.version, gdal.VersionInfo("--version"), numpy.__version__)' |
  Set-Content -LiteralPath (Join-Path $out 'runtime.txt')
if ($LASTEXITCODE -ne 0) { throw 'BLOCKED: không import được runtime GIS' }
foreach ($case in 'TC01','TC02','TC03') {
    & $py -B -X utf8 -m src --input (Join-Path $inputs $case) --output (Join-Path $out "$case.json") --html (Join-Path $out "$case.html") *> (Join-Path $out "$case.log")
    $exitCode = $LASTEXITCODE
    Set-Content -LiteralPath (Join-Path $out "$case.exit.txt") -Value $exitCode
}
Save-Manifest (Join-Path $out 'input_after.csv')
Compare-Object (Get-Content (Join-Path $out 'input_before.csv')) (Get-Content (Join-Path $out 'input_after.csv'))
Write-Host "Evidence: $out"
```

Nếu lệnh import không chạy, đánh dấu BLOCKED (môi trường), không chấm FAIL cho thuật toán. Nếu nguồn đổi hoặc phát sinh sidecar, ghi riêng lỗi NFR-05 và rà nguyên nhân. Tệp untracked có tham gia chạy cần lưu hash và bản sao ngoài Git vì `git diff` không chứa chúng.

## 3. Mở rộng sau khi ba ca đầu đạt

| Ca / truy vết | Đầu vào / thao tác | Đáp án, tiêu chí và giới hạn |
| --- | --- | --- |
| TC-04 · FR-03/06 | Tạo **bản dẫn xuất** của TC-02 ở thư mục chạy thử. Giữ nguyên NoData −9999, sửa đúng một pixel hợp lệ thành 0, lưu chỉ số hàng/cột và hash. | Vẫn 100 pixel thiếu; 0 là hợp lệ và min của band 1 = 0, RR03 vẫn INFO. Tham chiếu phải kiểm đúng pixel đã sửa, không sửa nguồn gốc. |
| TC-05 · FR-01/02/05/10 | Chạy bộ S3 realistic gồm GPKG, SHP đầy đủ sidecar, GeoJSON và TIFF. Kiểm nguồn và ghi rõ provenance từng tệp. | 6 lớp GPKG: mine_boundary/pit_boundary/benches/waste_dumps/haul_roads/survey_points có 1/1/8/1/6/12 đối tượng, EPSG:32648. Đối chiếu riêng SHP/GeoJSON/TIFF với OGR/GDAL; không xác nhận tên DEM lịch sử chỉ từ manifest. |
| TC-06 · FR-05/06/08 | Chạy 21 ca S3 từ `data/03_error_cases`; đối chiếu theo [CSV kỳ vọng](../data/04_expected_results/expected_qa_findings.csv). | Ghép theo đường dẫn và lớp khi có; so mã luật và mức, không chỉ PASS/FAIL. EC21 xuất hiện trong unsupported_files, không đòi record B02; EC12 PASS nghiệp vụ có RR03/INFO. Ca thiếu file là BLOCKED/NOT RUN, không tính true negative. |
| TC-07 · FR-02/04/07, NFR-01 | Giữ riêng S2 `data/public/cao_son.gpkg`, chạy sau khi chốt phiên bản. | Hai lớp: zone_e_marks 12, zone_e 1; EPSG:3405. Extent E/N [737543, 2328457, 738548, 2329544]; KC.1 = (738548, 2329156) là đối chiếu tham chiếu ngoài CLI theo CSV/PDF. Diện tích tính 514.925,5 m², hồ sơ ghi 515.100 m²; giữ cả hai. Diện tích và tọa độ từng mốc không phải trường JSON bắt buộc; đảo trục có thể không đổi diện tích nên phải so extent/điểm. |
| TC-08 · FR-02/03/05, NFR-01 | S2 `data/cases` và đối chứng trong `data/controls`: V1 đảo trục, V2 thiếu CRS, V3 lớp rỗng hợp lệ, V4 thiếu B08. | V2: hai SHP đều 11 điểm; bản thiếu .prj có CRS chưa xác định, bản đối chứng EPSG:3405. V3: empty_roads = 0; hai lớp khác 8 và 1. V1 và V4 là ca mở rộng: nếu phiên bản không kiểm tọa độ vượt miền hoặc chỉ thống kê band 1, ghi **ngoài năng lực hiện có**, không chấm đạt và không coi là lỗi FR chưa cam kết. V4: B08 mất đúng 100 pixel, ba band kia không đổi. |
| TC-09 · NFR-03/04/05/06 | Chạy lại lô 10/100/500 tệp và DEM thật trên máy đã ghi cấu hình; lấy benchmark đã lưu làm mốc tham khảo, không chạy kèm tác vụ nặng. | Mỗi lô ≥3 lượt, lưu thời gian trung vị, peak RAM, đầu vào/đầu ra, trạng thái cache; kiểm hash và số file, báo lỗi phát sinh. Chưa đặt SLA. Chỉ ghi “tái dựng từ lock” nếu thực sự dựng lại từ lock. |

Đối chiếu tham chiếu bằng OGR đọc chỉ định lớp, GDAL đọc chỉ định band và bảng nguồn PDF/CSV khi cần. Với dữ liệu thực Hà Tu v1, bắt đầu ở `data/03_public`, báo từng lớp/band theo bộ đáp án, không xem 61/61 hoặc 193/193 của công cụ tham chiếu là điểm của ứng dụng.

## 4. Phiếu ghi kết quả

| Ca | Mã commit / hash bản chạy | ID nguồn và SHA-256 | Kỳ vọng / thực tế | Kết luận | Bằng chứng |
| --- | --- | --- | --- | --- | --- |
| TC-01 | | | | NOT RUN | |
| TC-02 | | | | NOT RUN | |
| TC-03 | | | | NOT RUN | |

Kết luận dùng **PASS / FAIL / BLOCKED / NOT RUN / OUT OF SCOPE**. Ghi tên tệp, tên lớp hoặc band và giá trị sai cụ thể; không chỉ ghi ảnh chụp. Điều kiện chuyển sang vòng mở rộng: ba ca ưu tiên có đủ JSON/HTML/log, đối chiếu nguồn không đổi và không còn sai lệch làm mất lớp, nhầm NoData hoặc dừng giữa lô.
