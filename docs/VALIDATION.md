# Kiểm chứng thực nghiệm 2026-12-21

Mốc H015–H017: `7964585`, nhánh local `review/reorganize-code`. Runtime QGIS: Python 3.12.16, GDAL 3.13.3, NumPy 2.5.4. Sau sửa phép đo HANDLE Windows, runner đạt **74/74 test, không skip**, lint/format đạt. [Dữ liệu kiểm chứng](validation/2026-12-21.json) lưu số đo từng lượt và giới hạn; báo cáo gốc trong data không bị thay thế.

## Benchmark chạy được

Sinh các lô từ đúng nguồn trong `generate_benchmark_datasets.py`, đặt ở thư mục mới `benchmark_workspace/review_v7wi9pz4/datasets`. Gán đường dẫn manifest/output trên module để chạy `run_all_benchmarks()`; không đổi CLI/default của script. Mỗi kịch bản chạy ba tiến trình worker riêng.

| Kịch bản | Tệp quét/lượt | Record/lượt | Record ERROR/lượt | Trung vị (s) | Peak RAM cao nhất (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| batch_10 | 10 | 25 | 1 | 0.2660 | 72.68 |
| batch_100 | 100 | 220 | 4 | 1.4024 | 73.61 |
| batch_500 | 500 | 1095 | 20 | 7.0033 | 81.64 |
| real_dem_single | 1 | 1 | 0 | 0.4645 | 137.10 |

**Đây là kiểm chứng khả năng chạy và đo RAM, chưa phải baseline hiệu năng được cô lập.** Solver Conda và unit test chạy trùng một phần thời gian; không dùng bảng này để kết luận nhanh/chậm hơn báo cáo lịch sử. Cache hệ điều hành không được xóa/kiểm soát; nhãn cold_or_first/warm của script chưa chứng minh trạng thái cache thực tế.

Trong cả 12 JSON đầu ra, tập đường dẫn record sau chuẩn hóa đường dẫn tuyệt đối/case khớp chính xác tập tệp GIS đầu vào được liệt kê độc lập; tổng vector/raster/error bằng tổng record. Kiểm tra này chứng minh độ phủ của các lượt vừa chạy; không suy rộng thành xác suất cô lập mọi lỗi. Tại H016, khóa `crash_isolation_pct` của script ghi cứng 100, được loại khỏi dữ liệu kiểm chứng đã lưu. Trong batch_100, ca thiếu CRS có R01/WARNING, nên 5 tệp chèn lỗi tương ứng 4 record ERROR; batch_500 lặp lại năm nhóm nên có 20 ERROR trên 25 tệp chèn lỗi. Không dùng riêng số ERROR để tính recall.

RAM là Peak Working Set của tiến trình worker, gồm Python và thư viện native; đơn vị thực là MiB dù khóa cũ mang tên `_mb`. Giữ khóa cũ để tương thích. Lượt trước sửa RAM trả None, không dùng làm kết quả RAM.

## Crosscheck có dữ liệu

Tạo JSON realistic mới bằng pipeline hiện tại; cấu hình hai script chỉ dùng JSON này và các mẫu có thật. Tham chiếu là lệnh ogrinfo/gdalinfo trong runtime QGIS; raster tắt PAM để không tạo sidecar `.aux.xml`.

- Vector V1–V3: 3 tệp, 8 layer, **40/40 tiêu chí khớp**.
- Raster R1–R2: 2 tệp, **14/14 tiêu chí khớp**.
- V4–V6 và R3–R4: thiếu 5 tệp nguồn Tầng 3, danh sách trong JSON kiểm chứng. Không coi là đã crosscheck toàn bộ kế hoạch.
- Raw log, CSV, JSON và HTML của đợt thử ở `benchmark_workspace/review_v7wi9pz4/` (local, Git ignore); dữ liệu số đo gọn được lưu cùng tài liệu để review.

## Môi trường Conda độc lập

Solver conda-forge win-64 tìm được đúng Python 3.12.16/GDAL 3.13.3/NumPy 2.5.4. Tạo môi trường mới tại `%TEMP%/gis-conda-verify`, chạy runner strict thành công: **74/74 test, 0 skip**, lint/format đạt. Công cụ dev dùng .devtools đã ghim cho cùng CPython 3.12; QGIS/base không thay đổi.

[Lockfile Windows 64-bit](../environment.win-64.lock) xuất 71 gói đã cài. H023 đã tái tạo prefix mới từ lockfile với cache local offline: 71/71 URL/build/checksum khớp; runner strict **90/90 PASS, 0 skip**, lint/format 61 file đạt. Python/osgeo/NumPy nằm trong prefix mới; dùng lại .devtools đã ghim. [Bằng chứng H023](validation/2026-12-21-lock.json) ghi lệnh, môi trường và giới hạn. Cách tạo/kích hoạt và giới hạn nền tảng tại [DEVELOPMENT.md](DEVELOPMENT.md). Việc Conda đạt test không biến số đo benchmark QGIS ở trên thành số đo Conda.

## Phương pháp đã sửa ở H018–H019

- Benchmark giữ nguyên khóa/cột `crash_isolation_pct`, số lượt mặc định, CLI và chữ ký hàm. Giá trị mới là `min(100 × số tệp có ít nhất một record / số tệp GIS đầu vào)` qua các lượt hoàn tất; thay cho giá trị 100 ghi cứng. Tệp có ERROR vẫn được tính là đã có record; nhiều layer không làm tăng số tệp. Đây là độ phủ đầu ra ở cấp tệp, không phải độ phủ layer, recall QA hay xác suất chống crash.
- Mẫu số lấy từ việc liệt kê đầu vào độc lập, đối chiếu manifest. Mẫu rỗng/sai số tệp, tập tệp thay đổi trong lúc đo, record ngoài đầu vào hoặc bộ đếm JSON/stdout sai làm phép đo dừng. Thiếu record nhưng bộ đếm nhất quán cho tỷ lệ thấp hơn 100. Chưa phát hiện thay đổi nội dung tệp khi đường dẫn không đổi.
- Worker phải tạo JSON/HTML mới trong thư mục tạm của lượt rồi mới chuyển về tên output cũ. Worker lỗi/thiếu output/thiếu marker vẫn ném lỗi như cách gọi cũ; không công bố tỷ lệ thành công cho lượt crash. Các báo cáo tổng hợp cũ đã có trên đĩa không được coi là kết quả lần chạy thất bại; kiểm tra exit code và generated_at.
- JSON/CSV giữ cấu trúc cũ; Markdown dùng nhãn “Độ phủ tệp tối thiểu”. Nhãn `cold_or_first`/`warm` giữ để tương thích và chỉ biểu thị thứ tự lượt. Kiểm tra độ phủ chạy ngoài khoảng thời gian worker đo Batch → QA → JSON → HTML.
- Crosscheck raster tính độ dài hai vector affine đầy đủ và bao bốn góc, độc lập helper src. Đã test gdalinfo với north-up/xoay/xiên/identity/thiếu affine, cùng metadata cố tình sai. Thiếu affine ở cả hai phía là khớp metadata thiếu; scalar resolution cũ chỉ khớp pixel vuông. Tham chiếu: [GDAL geotransform](https://gdal.org/en/stable/tutorials/geotransforms_tut.html).
- Bộ test đo lường có 10 test, gồm thiếu record được đo 50%/0%, nhiều layer, ERROR, worker lỗi, đầu ra cũ, manifest sai và tương thích đường dẫn script cũ/mới.

## Lượt kiểm chứng tuần tự H020

Mã nguồn `dda65b2`; [số đo đầy đủ](validation/2026-12-21-measurement.json). Chạy 4 kịch bản × 3 lượt sau khi unit test và Conda solver đã kết thúc, không khởi chạy chúng đồng thời. Dùng lại đúng lô dữ liệu H016, ghi vào workspace mới `benchmark_workspace/measured_uiyz823x`.

| Kịch bản | Tệp/lượt | Record/lượt | Trung vị (s) | Peak RAM (MiB) | Độ phủ tối thiểu |
| --- | ---: | ---: | ---: | ---: | ---: |
| batch_10 | 10 | 25 | 0.1692 | 72.82 | 100.00% |
| batch_100 | 100 | 220 | 0.9274 | 73.64 | 100.00% |
| batch_500 | 500 | 1095 | 4.8379 | 81.64 | 100.00% |
| real_dem_single | 1 | 1 | 0.3324 | 137.59 | 100.00% |

Cả 12 lượt được kiểm tra độ phủ tự động theo phương pháp mới. Khóa JSON tổng hợp/row/trial và header CSV khớp cấu trúc trước sửa; các bộ đếm pipeline không đổi trong cả 12 lượt. Crosscheck R1/R2 đạt 14/14 tiêu chí; test affine riêng bao phủ thêm 5 dạng raster và metadata cố tình sai. QGIS và Conda đều đạt **84/84 test, không skip**, lint/format 60 file đạt.

Cache và các tiến trình nền ngoài tác vụ này chưa được kiểm soát. Vì vậy không dùng chênh lệch thời gian với H016 (có tải nền) để kết luận code nhanh hơn. Mức 100% là độ phủ đo trên đúng các lượt này, không phải một cam kết mọi đầu vào đều chống crash.

## RAM raster trước/sau H021–H022

Đối chiếu checker tại `c34d458` và `bdfd6e3`; [42 lượt đo và bằng chứng tương thích](validation/2026-12-21-raster-memory.json). Mỗi lượt dùng tiến trình QGIS Python mới, xen kẽ cũ/mới, 3 lượt mỗi cách trên từng mẫu. Chỉ đo `RasterQualityChecker.check`; peak RAM là working set tối đa của cả tiến trình worker, gồm import và cache GDAL. Không phải phép đo toàn pipeline.

| Mẫu | Cache GDAL | Peak cũ (MiB) | Peak mới (MiB) | Giảm |
| --- | --- | ---: | ---: | ---: |
| Float32 2048² tiled | 64 MiB | 119.01 | 81.73 | 31.33% |
| Float32 4096² striped | 64 MiB | 286.99 | 131.39 | 54.22% |
| Float32 4096² tiled | 64 MiB | 285.71 | 133.69 | 53.21% |
| Float32 8192² tiled | 64 MiB | 760.85 | 133.59 | 82.44% |
| DEM Hà Tu có sẵn | 64 MiB | 135.20 | 88.97 | 34.19% |
| Float32 8192² tiled | Mặc định runtime | 953.62 | 338.53 | 64.50% |
| DEM Hà Tu có sẵn | Mặc định runtime | 135.25 | 88.87 | 34.29% |

Bảng lấy peak lớn nhất trong 3 lượt, đơn vị MiB. Dữ liệu tổng hợp được tạo trong workspace mới, Float32 với giá trị `row*13+column`, thay bằng NoData `-9999` nếu chia hết cho 37; DEFLATE/PREDICTOR=3, tile 256×256 hoặc striped mặc định. JSON lưu phương pháp, từng số đo và mức cache thực tế; DEM gốc không đổi. Cả 42 kết quả QA khớp giữa cũ/mới và hai cấu hình cache.

Code ứng dụng dùng [`Band.ReadAsArray`](https://gdal.org/en/stable/api/python/raster_api.html#osgeo.gdal.Band.ReadAsArray) với cửa sổ tối đa 512×512, không đổi cache GDAL. Do đó chỉ mảng NumPy/mask/pixel hợp lệ được giới hạn; RAM tổng vẫn tùy cache và driver. Giới hạn cache 64 MiB thuộc riêng tiến trình thử nghiệm, không áp dụng ngầm cho CLI.

Thời gian từng lượt được giữ trong JSON nhưng chưa dùng để khẳng định tăng tốc: cache hệ điều hành và tải nền không được kiểm soát. Với mẫu striped 4096², trung vị tăng từ 0.3677 lên 0.3897 giây trong lượt đo này; cần cân nhắc chi phí nhiều lần đọc theo cửa sổ trên các layout khác. Kết quả hiện tại chứng minh giảm RAM trên các mẫu đã đo, không bảo đảm thời gian giảm hoặc peak cố định với mọi raster.

Kiểm chứng tương thích: 216 trường hợp pixel đối chiếu với implementation cũ, 66 record/4 bộ dữ liệu khớp sau bỏ timestamp batch, 9 chữ ký phương thức cũ không đổi. Thêm 6 test cửa sổ/biên/ngưỡng/lỗi đọc/GeoTIFF; runner strict trên QGIS và Conda đều **90/90 PASS, 0 skip**, lint và format 61 file đạt. Script thử, snapshot và raster tổng hợp giữ local tại `benchmark_workspace/raster_obvlk59d/`; suite không phụ thuộc workspace này.

## Giới hạn còn lại

- Khi cần thí nghiệm cold/warm-cache có kiểm soát hoặc kết luận hiệu năng cho luận văn, cần quy trình đo riêng; lượt H020 không tự kiểm soát cache/tiến trình nền của hệ điều hành.
- Chỉ hoàn tất crosscheck Tầng 3 khi có đúng dữ liệu nguồn; không sinh dữ liệu thay thế.

Chi tiết thao tác và kết quả môi trường nằm trong [HISTORY.md](../HISTORY.md), H015–H022. Bảng số đo đầu tài liệu thuộc H016 trước sửa phương pháp; không tự cập nhật báo cáo lịch sử bằng code mới.

## H025 — Xác minh và lưu bằng chứng nghiệm thu

[Báo cáo](TEST_EXECUTION_REPORT.md) và [kho bằng chứng](validation/acceptance_20261221/README.md) lưu lô chạy trên snapshot 4c6ae98: 12 lượt CLI exit 0, 10 nhóm/73 đối chiếu đạt, 2 lượt chẩn đoán ngoài phạm vi. H025 xác minh 53 hash nguồn, 26 tệp snapshot và 62 tệp bằng chứng sao chép nguyên byte; không chạy lại ứng dụng, không cộng vào 90 unit test.

Hai gói nguồn ở thư mục cùng cấp repository đã được xác minh, xem [context dữ liệu](../data/CONTEXT.md). Điều này không thay đổi các mục thiếu đường dẫn nguồn ở H016/H020 và không chứng minh toàn bộ crosscheck đã chạy lại. Đối chiếu OGR/GDAL dùng chung thư viện với ứng dụng, không phải engine GIS độc lập. TC09 hiệu năng không được chạy trong lô nghiệm thu này.
