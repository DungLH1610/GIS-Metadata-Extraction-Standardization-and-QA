# Nhật Ký Công Việc - Đồ Án Tốt Nghiệp 🎓

**Đề tài:** Xây dựng công cụ tự động trích rút, chuẩn hóa metadata và đánh giá sơ bộ chất lượng dữ liệu GIS phục vụ mỏ lộ thiên.
**Thời gian thực hiện:** 12 Tuần
**Mục tiêu:** Xây dựng công cụ CLI, xử lý Vector/Raster, chuẩn hóa JSON.

---

## 📅 Tuần 1: Khảo sát bài toán & Thu thập dữ liệu
**Mục tiêu tuần:** Chốt phạm vi đề tài, cài đặt môi trường, tải dữ liệu DEM công khai.

### Ngày 1 (12/10/2026)
- [x] **Nhiệm vụ:** Thiết lập môi trường và đọc tài liệu.
- **Chi tiết hoàn thành:** Đã cài đặt xong QGIS(3.44.15), Python(version), GDAL và GeoPandas.
- **Khó khăn (nếu có):** Lỗi path khi cài GDAL trên Windows, đã fix bằng cách dùng conda prompt.
- **Kế hoạch ngày mai:** Phân tích cấu trúc file .shp và .gpkg.

### Ngày 2 (13/10/2026)
- [ ] **Nhiệm vụ:** Phân tích định dạng dữ liệu (Shapefile, GeoPackage, GeoJSON, GeoTIFF).
- **Chi tiết hoàn thành:*Nắm bắt được khái niệm của 4 định dạng dữ liệu, cấu trúc của từng loại và điểm khác nhau trong cáu trúc* 
- **Khó khăn (nếu có):*Tạo thử định dạng shapefile.shp và test dữ liệu bằng python chưa thành công  * 
- **Kế hoạch ngày mai:*Lập danh sách Metadata cần trích rút* 

### Ngày 3 (14/10/2026)
- [ ] **Nhiệm vụ:** Lập danh sách Metadata cần trích rút.
- **Chi tiết hoàn thành:** 
Giải thích ra từng tiêu chí về chỉ tiêu của Vector và Raster


- [ ] **Nhiệm vụ:** Thu thập dữ liệu nền công khai (DEM Copernicus/USGS).
- **Chi tiết hoàn thành:** 

### Ngày 5 (16/10/2026)
- [ ] **Nhiệm vụ:** Viết đặc tả và chốt cứng phạm vi đề tài.
- **Chi tiết hoàn thành:** 


## 📅 Tuần 1: Khảo sát bài toán & Thu thập dữ liệu
### Ngày 3
- [ ] **Nhiệm vụ:** Bổ sung các lớp dữ liệu vận hành
---

## 📅 Tuần 3: Phát triển Module đọc Vector (Mẫu áp dụng TDD 5 ngày)
**Mục tiêu tuần:** Viết mã Python dùng GDAL/OGR xuất metadata Vector ra JSON khớp 100% ground truth.

### Ngày 1: Chuẩn bị Test Case
- [ ] **Nhiệm vụ:** Định nghĩa file đầu vào và kết quả mong muốn.
- **Kết quả:** Đã tạo 1 file `test_polygon.shp` cực nhỏ gọn.

### Ngày 2: Code lõi cơ bản (Core Logic)
- [ ] **Nhiệm vụ:** Viết script đọc dữ liệu và in ra console.
- **Kết quả:** 

### Ngày 3: Định dạng Đầu ra (Formatting)
- [ ] **Nhiệm vụ:** Đưa code vào class, xuất chuẩn JSON.
- **Kết quả:** 

### Ngày 4: Xử lý ngoại lệ (Exceptions)
- [ ] **Nhiệm vụ:** Bắt lỗi vặt (sai đường dẫn, file hỏng, thiếu trường).
- **Kết quả:** 

### Ngày 5: Unit Test & Commit
- [ ] **Nhiệm vụ:** Chạy lại Test case ngày 1, nghiệm thu và đẩy code lên Github.
- **Kết quả:** 

---
*Ghi chú: Copy template của tuần/ngày tương ứng và dán vào các tuần tiếp theo khi thực hiện.*