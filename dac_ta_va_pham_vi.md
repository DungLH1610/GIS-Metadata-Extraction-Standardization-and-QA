# ĐẶC TẢ BÀI TOÁN VÀ PHẠM VI ĐỒ ÁN (SCOPE)

## 1. Phát biểu bài toán ngắn gọn
Dữ liệu không gian GIS phục vụ mỏ lộ thiên (ranh giới mỏ, đường vận tải, bãi thải, mô hình độ cao...) thường được lưu trữ dưới nhiều định dạng khác nhau với metadata không đồng nhất, dễ bị lỗi hệ tọa độ (CRS) hoặc lỗi hình học. 
**Mục tiêu đề tài:** Xây dựng một công cụ phần mềm tự động quét, nhận dạng định dạng, trích rút thông tin metadata, chuẩn hóa về định dạng JSON và đánh giá sơ bộ chất lượng cho tập dữ liệu GIS mỏ lộ thiên.

## 2. Phạm vi dữ liệu (In-Scope)
Đồ án cam kết chỉ xử lý trong các giới hạn sau:
*   **Loại mỏ:** Chỉ tập trung vào dữ liệu GIS phục vụ **mỏ lộ thiên**.
*   **Định dạng bắt buộc hỗ trợ:** Vector (Shapefile, GeoPackage, GeoJSON) và Raster (GeoTIFF)[cite: 7].
*   **Không gian:** Chỉ xử lý dữ liệu 2D và 2.5D[cite: 7].
*   **Sản phẩm đầu ra:** Dữ liệu metadata chuẩn hóa dạng JSON và chạy công cụ theo lô (batch processing) qua giao diện dòng lệnh (CLI)[cite: 7].

## 3. Các giới hạn tuyệt đối KHÔNG làm (Out-of-Scope)
Để đảm bảo tính khả thi trong thời gian quy định, đề tài nghiêm ngặt **loại trừ** các nội dung sau (để dành cho hướng phát triển tương lai)[cite: 7]:
1.  **Tuyệt đối không** xử lý dữ liệu mỏ hầm lò[cite: 7].
2.  **Không** xử lý mô hình địa chất 3D (geological solid model), full 3D GIS, CAD, BIM, hay Point Cloud/LiDAR[cite: 7].
3.  **Không** xử lý các định dạng độc quyền (proprietary formats) của các phần mềm khai khoáng thương mại[cite: 7].
4.  **Không** áp dụng AI/Machine Learning để tự động đoán ngữ nghĩa của metadata[cite: 7].
5.  **Không** xây dựng các hệ thống giao diện (GUI) web hoặc phần mềm đa người dùng phức tạp[cite: 7].