# Kiểm chứng thực nghiệm 2026-12-21

Mã nguồn: `7964585`, nhánh local `review/reorganize-code`. Runtime QGIS: Python 3.12.16, GDAL 3.13.3, NumPy 2.5.4. Sau sửa phép đo HANDLE Windows, runner đạt **74/74 test, không skip**, lint/format đạt. [Dữ liệu kiểm chứng](validation/2026-12-21.json) lưu số đo từng lượt và giới hạn; báo cáo gốc trong data không bị thay thế.

## Benchmark chạy được

Sinh các lô từ đúng nguồn trong `generate_benchmark_datasets.py`, đặt ở thư mục mới `benchmark_workspace/review_v7wi9pz4/datasets`. Gán đường dẫn manifest/output trên module để chạy `run_all_benchmarks()`; không đổi CLI/default của script. Mỗi kịch bản chạy ba tiến trình worker riêng.

| Kịch bản | Tệp quét/lượt | Record/lượt | Record ERROR/lượt | Trung vị (s) | Peak RAM cao nhất (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| batch_10 | 10 | 25 | 1 | 0.2660 | 72.68 |
| batch_100 | 100 | 220 | 4 | 1.4024 | 73.61 |
| batch_500 | 500 | 1095 | 20 | 7.0033 | 81.64 |
| real_dem_single | 1 | 1 | 0 | 0.4645 | 137.10 |

**Đây là kiểm chứng khả năng chạy và đo RAM, chưa phải baseline hiệu năng được cô lập.** Solver Conda và unit test chạy trùng một phần thời gian; không dùng bảng này để kết luận nhanh/chậm hơn báo cáo lịch sử. Cache hệ điều hành không được xóa/kiểm soát; nhãn cold_or_first/warm của script chưa chứng minh trạng thái cache thực tế.

Trong cả 12 JSON đầu ra, tập đường dẫn record sau chuẩn hóa đường dẫn tuyệt đối/case khớp chính xác tập tệp GIS đầu vào được liệt kê độc lập; tổng vector/raster/error bằng tổng record. Kiểm tra này chứng minh độ phủ của các lượt vừa chạy; không suy rộng thành xác suất cô lập mọi lỗi. Khóa `crash_isolation_pct` của script hiện ghi cứng 100, được loại khỏi dữ liệu kiểm chứng đã lưu. Trong batch_100, ca thiếu CRS có R01/WARNING, nên 5 tệp chèn lỗi tương ứng 4 record ERROR; batch_500 lặp lại năm nhóm nên có 20 ERROR trên 25 tệp chèn lỗi. Không dùng riêng số ERROR để tính recall.

RAM là Peak Working Set của tiến trình worker, gồm Python và thư viện native; đơn vị thực là MiB dù khóa cũ mang tên `_mb`. Giữ khóa cũ để tương thích. Lượt trước sửa RAM trả None, không dùng làm kết quả RAM.

## Crosscheck có dữ liệu

Tạo JSON realistic mới bằng pipeline hiện tại; cấu hình hai script chỉ dùng JSON này và các mẫu có thật. Tham chiếu là lệnh ogrinfo/gdalinfo trong runtime QGIS; raster tắt PAM để không tạo sidecar `.aux.xml`.

- Vector V1–V3: 3 tệp, 8 layer, **40/40 tiêu chí khớp**.
- Raster R1–R2: 2 tệp, **14/14 tiêu chí khớp**.
- V4–V6 và R3–R4: thiếu 5 tệp nguồn Tầng 3, danh sách trong JSON kiểm chứng. Không coi là đã crosscheck toàn bộ kế hoạch.
- Raw log, CSV, JSON và HTML của đợt thử ở `benchmark_workspace/review_v7wi9pz4/` (local, Git ignore); dữ liệu số đo gọn được lưu cùng tài liệu để review.

## Môi trường Conda độc lập

Solver conda-forge win-64 tìm được đúng Python 3.12.16/GDAL 3.13.3/NumPy 2.5.4. Tạo môi trường mới tại `%TEMP%/gis-conda-verify`, chạy runner strict thành công: **74/74 test, 0 skip**, lint/format đạt. Công cụ dev dùng .devtools đã ghim cho cùng CPython 3.12; QGIS/base không thay đổi.

[Lockfile Windows 64-bit](../environment.win-64.lock) xuất 71 gói đã cài; chưa tạo thêm môi trường thứ hai từ lockfile. Cách tạo/kích hoạt và giới hạn nền tảng tại [DEVELOPMENT.md](DEVELOPMENT.md). Việc Conda đạt test không biến số đo benchmark QGIS ở trên thành số đo Conda.

## Việc tiếp theo

- Sửa phương pháp ghi nhận cô lập lỗi, bổ sung kiểm tra độ phủ theo tệp/case và ca worker thất bại; giữ schema/cờ/interface cũ.
- Crosscheck raster còn dùng hai thành phần đường chéo affine khi tính resolution; cần ca xoay/xiên độc lập và phép đo chiều dài vector pixel phù hợp.
- Chạy lại benchmark ở khoảng thời gian không có tác vụ kiểm thử/solver cạnh tranh tài nguyên khi cần baseline để dùng trong luận văn.
- Chỉ hoàn tất crosscheck Tầng 3 khi có đúng dữ liệu nguồn; không sinh dữ liệu thay thế.

Chi tiết thao tác và kết quả môi trường nằm trong [HISTORY.md](../HISTORY.md), H015–H017.
