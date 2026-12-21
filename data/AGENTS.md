# Làm việc với dữ liệu GIS

- Tra [CONTEXT.md](CONTEXT.md) trước; đọc manifest/ground truth/summary phù hợp thay vì quét toàn bộ cây dữ liệu.
- Giữ nguyên dữ liệu gốc và fixture lỗi có chủ đích. Thao tác sửa/sinh lại chỉ thực hiện trong phạm vi tác vụ.
- Shapefile là một cụm tệp; copy/move phải giữ sidecar cùng tên, trừ ca kiểm thử cố ý thiếu sidecar.
- Phân biệt dữ liệu mô phỏng, dữ liệu công khai và sản phẩm dẫn xuất; giữ provenance và nguồn khi cập nhật.
- Báo cáo JSON/HTML/CSV đã lưu là snapshot. Khi chạy thử, ghi ra thư mục tạm ngoài thư mục đang quét.
- Không đọc nhị phân `.tif`, `.gpkg`, `.shp`, `.qgz` như văn bản. Dùng GDAL/OGR cho metadata, không tự tái tạo dữ liệu bị thiếu.
- Không chỉnh báo cáo/ground truth để che sai lệch code. Ghi riêng phiên bản môi trường và lý do cập nhật baseline khi thực sự tái lập.
