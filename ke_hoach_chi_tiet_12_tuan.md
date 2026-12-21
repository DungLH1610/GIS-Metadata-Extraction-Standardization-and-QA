# KẾ HOẠCH ĐỒ ÁN TỐT NGHIỆP (12 TUẦN)
**Đề tài:** Xây dựng công cụ tự động trích rút, chuẩn hóa metadata và đánh giá sơ bộ chất lượng dữ liệu GIS phục vụ mỏ lộ thiên.

---

## I. KẾ HOẠCH SƠ BỘ (4 GIAI ĐOẠN)
Chiến lược thực hiện tập trung vào việc phát triển công cụ giao diện dòng lệnh (CLI) và sử dụng tối đa dữ liệu mô phỏng để đảm bảo tiến độ.

1. **Giai đoạn 1 (Tuần 1-2) - Chuẩn bị & Thiết kế:** Khóa phạm vi đề tài, tải dữ liệu không gian công khai (DEM), thiết kế cấu trúc JSON và tạo bộ dữ liệu mô phỏng cơ sở.
2. **Giai đoạn 2 (Tuần 3-7) - Phát triển Core Pipeline:** Lập trình các module đọc dữ liệu Vector và Raster, chuẩn hóa metadata đầu ra và xây dựng các hàm kiểm tra chất lượng dữ liệu cơ bản.
3. **Giai đoạn 3 (Tuần 8-10) - Kiểm thử & Đánh giá:** Chủ động tạo các tập tin chứa lỗi (error cases), xây dựng bộ dữ liệu bán mô phỏng giống thực tế và thực hiện kiểm thử xử lý theo lô (batch processing).
4. **Giai đoạn 4 (Tuần 11-12) - Đóng gói & Báo cáo:** Đối chiếu kết quả chéo với phần mềm QGIS/GDAL, hoàn thiện báo cáo/luận văn và chuẩn bị kịch bản demo.

---

## II. KẾ HOẠCH CHI TIẾT TỪNG TUẦN

### Tuần 1: Khảo sát bài toán & Thu thập dữ liệu sớm
*   **Đầu vào:** Các tập dữ liệu GIS mẫu đơn giản, tài liệu hướng dẫn GDAL/OGR và QGIS.
*   **Công việc:** Khảo sát 4 định dạng bắt buộc (Shapefile, GeoPackage, GeoJSON, GeoTIFF) và tải sớm dữ liệu DEM công khai.
*   **Đầu ra:** Tài liệu đặc tả bài toán, danh sách metadata cần trích rút, và file DEM cơ sở.
*   **Tiêu chí hoàn thành:** Chốt cứng giới hạn phạm vi đề tài (không hầm lò, không 3D, không GUI phức tạp).

### Tuần 2: Thiết kế Metadata Schema & Tạo dữ liệu mô phỏng
*   **Đầu vào:** Danh sách các trường metadata đã chốt từ Tuần 1.
*   **Công việc:** Thiết kế cấu trúc JSON chuẩn hóa và tự tạo bộ dữ liệu `Synthetic_OpenPit_v1`.
*   **Đầu ra:** Bản thiết kế JSON Schema và bộ dữ liệu mô phỏng (5 lớp vector, 1 lớp raster) có sẵn ground truth.
*   **Tiêu chí hoàn thành:** Lược đồ metadata ổn định; bộ dữ liệu mô phỏng có hệ tọa độ rõ ràng và ít nhất 2 loại geometry.

### Tuần 3: Phát triển Module đọc Vector
*   **Đầu vào:** Bộ dữ liệu mô phỏng `Synthetic_OpenPit_v1`.
*   **Công việc:** Viết mã Python (GDAL/OGR) đọc Shapefile, GeoJSON, GeoPackage (trích xuất geometry, CRS, bounding box, schema...).
*   **Đầu ra:** Module `VectorMetadataExtractor`.
*   **Tiêu chí hoàn thành:** Kết quả xuất ra khớp hoàn toàn 100% với ground truth.

### Tuần 4: Phát triển Module đọc Raster
*   **Đầu vào:** File GeoTIFF mô phỏng và DEM công khai.
*   **Công việc:** Lập trình đọc GeoTIFF (độ phân giải, extent, NoData, min/max, CRS, band count).
*   **Đầu ra:** Module `RasterMetadataExtractor`.
*   **Tiêu chí hoàn thành:** Trích xuất thành công và chính xác thông tin từ ít nhất 1 file DEM.

### Tuần 5: Chuẩn hóa Metadata & Xử lý Batch (Theo lô)
*   **Đầu vào:** Raw metadata từ Tuần 3 và Tuần 4.
*   **Công việc:** Hợp nhất kết quả, chuẩn hóa tên trường, xây dựng công cụ quét toàn bộ thư mục xử lý hàng loạt.
*   **Đầu ra:** Công cụ CLI tự động xuất file JSON tổng hợp.
*   **Tiêu chí hoàn thành:** Tất cả các định dạng bắt buộc đều chạy mượt mà ra một cấu trúc JSON duy nhất.

### Tuần 6: Phát triển Module kiểm tra chất lượng Vector
*   **Đầu vào:** Dữ liệu vector mô phỏng.
*   **Công việc:** Thuật toán phát hiện lỗi: thiếu CRS, geometry rỗng/không hợp lệ, trùng lặp ID, NULL attributes.
*   **Đầu ra:** Module `VectorQualityChecker`.
*   **Tiêu chí hoàn thành:** Báo đúng trạng thái PASS/FAIL dựa trên quy tắc đã định.

### Tuần 7: Phát triển Module kiểm tra chất lượng Raster & Báo cáo
*   **Đầu vào:** Dữ liệu raster mô phỏng.
*   **Công việc:** Phát hiện lỗi thiếu CRS, thiếu georeference, NoData bất thường; viết script tạo báo cáo HTML tĩnh.
*   **Đầu ra:** Module `RasterQualityChecker` và template báo cáo HTML.
*   **Tiêu chí hoàn thành:** Tự động phát hiện 3-5 lỗi cơ bản của raster.

### Tuần 8: Xây dựng bộ dữ liệu kiểm thử lỗi (Error Cases)
*   **Đầu vào:** Bộ dữ liệu cơ sở `Synthetic_OpenPit_v1`.
*   **Công việc:** Cố ý chỉnh sửa tạo file lỗi (missing_crs, invalid_polygon, raster_nodata) để kiểm tra khả năng chịu lỗi.
*   **Đầu ra:** Thư mục `TestCases` chứa toàn bộ các file lỗi.
*   **Tiêu chí hoàn thành:** Bao phủ đầy đủ các trường hợp lỗi tối thiểu được đặc tả.

### Tuần 9: Xây dựng bộ dữ liệu bán mô phỏng (Realistic)
*   **Đầu vào:** Mô hình DEM thực tế.
*   **Công việc:** Giả lập moong mỏ, số hóa bench, vẽ mạng lưới đường, tạo lỗ khoan trên nền DEM; gán thuộc tính nghiệp vụ.
*   **Đầu ra:** Bộ dữ liệu `OpenPit_Realistic_v1`.
*   **Tiêu chí hoàn thành:** Dữ liệu đủ phức tạp, nhất quán về không gian cho kiểm thử tích hợp.

### Tuần 10: Kiểm thử Tích hợp & Đánh giá Hiệu năng
*   **Đầu vào:** Source code hoàn chỉnh, Error Cases, bộ dữ liệu Realistic.
*   **Công việc:** Chạy tool trên số lượng lớn tập tin (100-500 file) để đo lường tổng thời gian, RAM, khả năng bắt lỗi.
*   **Đầu ra:** Bảng số liệu Benchmark chi tiết.
*   **Tiêu chí hoàn thành:** Có số liệu định lượng chứng minh tốc độ và độ ổn định.

### Tuần 11: Đối chiếu kết quả & Hoàn thiện Code
*   **Đầu vào:** Các file JSON metadata xuất ra từ công cụ.
*   **Công việc:** Dùng QGIS, `gdalinfo` để kiểm tra chéo (cross-check); sửa các bug cuối cùng.
*   **Đầu ra:** Phiên bản Code freeze và bảng đánh giá độ chính xác tổng thể.
*   **Tiêu chí hoàn thành:** Cung cấp bằng chứng định lượng phần mềm chạy chính xác.

### Tuần 12: Viết luận văn & Chuẩn bị Demo
*   **Đầu vào:** Source code, benchmark, bảng đánh giá chéo.
*   **Công việc:** Đóng gói ứng dụng, viết luận văn, thiết kế slide, chuẩn bị dataset demo (bộ chuẩn & bộ lỗi).
*   **Đầu ra:** Source code hoàn thiện, file chạy, quyển luận văn, slide bảo vệ.
*   **Tiêu chí hoàn thành:** Demo trực tiếp mượt mà, không crash.

---

## III. CHIẾN LƯỢC PHÂN RÃ CÔNG VIỆC HÀNG NGÀY (DAILY BREAKDOWN)

Để kiểm soát rủi ro trong giai đoạn lập trình (Tuần 3 - Tuần 7), áp dụng chu trình phát triển 5 ngày hướng kiểm thử (TDD):

| Ngày | Giai đoạn | Công việc cụ thể | Tiêu chí nghiệm thu |
| :--- | :--- | :--- | :--- |
| **Ngày 1** | Chuẩn bị Test Case | Xác định đầu vào (1 file cụ thể) và viết trước kết quả mong muốn (ground truth). | Tạo thành công 1 file dữ liệu test nhỏ/đơn giản nhất. |
| **Ngày 2** | Code Lõi (Core Logic) | Viết script Python chỉ đọc và in kết quả ra màn hình console (chưa cần class/hàm đẹp). | Thư viện GDAL/GeoPandas đọc file và chạy đúng thuật toán. |
| **Ngày 3** | Định dạng Đầu ra | Đưa code rời rạc vào class/hàm. Gắn output vào cấu trúc JSON đã thiết kế. | Dữ liệu output khớp với JSON Schema chuẩn. |
| **Ngày 4** | Xử lý Ngoại lệ | Viết `try-catch` bắt lỗi vặt (sai đường dẫn, file hỏng, field trống). | Chương trình không bị crash khi gặp file bất thường. |
| **Ngày 5** | Unit Test & Commit | Chạy công cụ đối chiếu với Test Case Ngày 1. | Kết quả khớp (PASS) -> Commit code lên Git -> Kết thúc tuần. |

---

## IV. KẾ HOẠCH CHI TIẾT TỪNG NGÀY (TUẦN 1 & TUẦN 2)

### TUẦN 1: Khảo sát & Khóa phạm vi
- **Ngày 1:** Cài đặt môi trường (VS Code, Python, QGIS, GDAL, GeoPandas) & Khởi tạo Git repo.
- **Ngày 2:** Khảo sát bản chất 4 định dạng bắt buộc (Shapefile, GeoPackage, GeoJSON, GeoTIFF) qua ví dụ tạo từ QGIS.
- **Ngày 3:** Chốt danh sách các trường Metadata mục tiêu cần trích xuất cho Vector và Raster.
- **Ngày 4:** Thu thập dữ liệu nền công khai (tải file mẫu DEM `.tif` chuẩn).
- **Ngày 5:** Soạn thảo "Đặc tả bài toán và Phạm vi đồ án" -> Chốt cứng các giới hạn (Out-of-scope).

### TUẦN 2: Thiết kế Schema & Dữ liệu mô phỏng
- **Ngày 1:** Thiết kế cấu trúc `metadata_schema_template.json` gồm 6 khối cốt lõi.
- **Ngày 2:** Tạo dự án QGIS, vẽ 2 lớp cơ bản: Ranh giới mỏ (`mine_boundary`) và Ranh giới moong (`pit_boundary`) dạng Polygon.
- **Ngày 3:** Bổ sung lớp Đường vận tải (`haul_roads` - Line) và Lỗ khoan (`blast_holes` - Point) đạt chuẩn 5 lớp vector.
- **Ngày 4:** Đưa file Raster (DEM) vào bộ dữ liệu, kiểm tra độ lệch tọa độ (chấp nhận sai lệch cho dữ liệu mô phỏng).
- **Ngày 5:** Ghi nhận bảng đáp án "Ground Truth" (số đối tượng, CRS, bounding box) lưu thành file văn bản để đối chiếu.