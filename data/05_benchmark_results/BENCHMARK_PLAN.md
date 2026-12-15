# KẾ HOẠCH KIỂM THỬ TÍCH HỢP & ĐÁNH GIÁ HIỆU NĂNG (TUẦN 10)

## 1. Mục tiêu
- Đo lường hiệu năng định lượng (thời gian thực thi, thông lượng xử lý, mức sử dụng bộ nhớ RAM đỉnh) của toàn bộ pipeline Batch + QA + xuất JSON/HTML khi mở rộng quy mô dữ liệu.
- Xác nhận độ ổn định (**Crash Isolation = 100%**) và tỷ lệ xử lý thành công tệp hợp lệ (**Batch Success Rate ≥ 95%**) ở quy mô lô lớn (100–500 tệp).
- Kiểm chứng khả năng tương thích trên dữ liệu GIS công khai ngoài hệ thống (Tầng 3 — không do sinh viên tự tạo).

## 2. Cấu hình môi trường đo
- Thông số chi tiết được ghi nhận tự động tại `data/05_benchmark_results/environment_info.json` (OS, CPU, RAM, Python, GDAL).
- **Điều kiện chạy:** Chạy tuần tự trên cùng một máy, đóng các ứng dụng nặng (QGIS, trình duyệt nhiều tab) trước khi đo; chạy 1 lượt làm nóng (hoặc ghi rõ lượt 1 cold-cache và lượt 2–3 warm-cache).

## 3. Kịch bản 3 mức tải Benchmark
Mỗi bộ tải được tạo bằng cách nhân bản có kiểm soát từ các mẫu đa định dạng (`.gpkg`, `.shp`, `.geojson`, `.tif` nhẹ) kèm tỷ lệ cố định **~5–10% tệp lỗi** (hỏng/thiếu CRS/invalid geometry) để kiểm tra đồng thời cả tốc độ lẫn khả năng cô lập lỗi:

| Kịch bản | Thư mục nguồn (local) | Số tệp GIS | Tỷ lệ tệp lỗi cài thêm | Số lần chạy lặp | Chỉ số ghi nhận |
| :---: | --- | :---: | :---: | :---: | --- |
| **B1 — Nhỏ** | `benchmark_workspace/batch_10/` | 10 tệp | 1 tệp lỗi (~10%) | 3 lần | Dung lượng (MB), Min/Median/Max Time (s), Files/s, Peak RAM (MB), Success Rate |
| **B2 — Trung bình** | `benchmark_workspace/batch_100/` | 100 tệp | 5 tệp lỗi (~5%) | 3 lần | Dung lượng (MB), Min/Median/Max Time (s), Files/s, Peak RAM (MB), Success Rate |
| **B3 — Lớn** | `benchmark_workspace/batch_500/` | 500 tệp | 25 tệp lỗi (~5%) | 3 lần | Dung lượng (MB), Min/Median/Max Time (s), Files/s, Peak RAM (MB), Success Rate |

*(Lưu ý: Với tệp GeoTIFF trong lô 100–500 tệp, sử dụng bản mẫu GeoTIFF nhỏ/vừa để tổng dung lượng lô 500 tệp giữ ở mức hợp lý cho ổ đĩa máy cá nhân, đồng thời đo thêm 1 ca riêng cho tệp DEM thực `mo_ha_tu.tiff` dung lượng lớn.)*

## 4. Kịch bản kiểm thử tương thích Tầng 3 (Ngày 4)
- Chạy công cụ CLI trên bộ dữ liệu GIS công khai độc lập (như `data/ha_tu_gis_pilot_v1/` và các tệp GeoJSON/Shapefile công khai đã thu thập).
- Ghi nhận kết quả vào bảng tương thích: `Dataset | Format | CRS | Feature/Pixel | Result | Problem`.