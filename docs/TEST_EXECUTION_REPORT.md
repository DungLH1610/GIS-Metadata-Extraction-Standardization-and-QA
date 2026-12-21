# HaTuGis · Kết quả chạy kịch bản kiểm thử ngày 21/12/2026

Phiên bản chạy: `4c6ae9866fcb629a81647d05be8dc6ad5a36e3bb`. Bản chạy tách riêng, gồm các tệp `src/` và `schemas/` đã đối chiếu hash với checkout sạch ở phạm vi ứng dụng. Python 3.12.16, GDAL 3.13.3, NumPy 2.5.4 trong runtime QGIS Windows. Các bộ đầu vào được sao chép sang thư mục chạy riêng; tắt GDAL PAM, kiểm tập tệp và SHA-256 trước/sau. **53 tệp nguồn đã được đối chiếu lại, không thay đổi.** Không chỉnh mã ứng dụng. Đợt rà tài liệu H025 đối chiếu lại 53 hash nguồn, 26 tệp snapshot với commit gốc, 12 JSON/HTML/log và manifest trước/sau; xác nhận 73 phép so thuộc 10 nhóm đạt. Đây là kiểm tra bằng chứng đã lưu, không phải chạy lại CLI trên HEAD mới.

- Kịch bản: [TEST_SCENARIO.md](TEST_SCENARIO.md).
- Luồng và ma trận: [TEST_TRACEABILITY.md](TEST_TRACEABILITY.md).
- Bằng chứng: [EVIDENCE.json](validation/acceptance_20261221/EVIDENCE.json), [mã kiểm thử gốc](validation/acceptance_20261221/run_acceptance.py), [kết quả chi tiết](validation/acceptance_20261221/results/) và [hướng dẫn tái lập](validation/acceptance_20261221/README.md). Các bản này được lưu trong Git; workspace gốc `benchmark_workspace/acceptance_20261221_8284d456/` vẫn giữ local. Bản JSON lưu kết quả so sánh, phiên bản, hash, lệnh và trạng thái trước/sau; HTML là kết quả do phần mềm thực sự tạo.
- Một lượt khởi tạo trước đó không chạy được vì QGIS không tìm thấy git.exe theo PATH. Đã dùng đường dẫn tuyệt đối và chạy lại; không tính lượt khởi tạo vào kết quả.

H028 chỉ xử lý đường dẫn máy/thông tin cá nhân để chia sẻ: đường dẫn trong JSON/HTML/log được đổi sang tương đối hoặc ký hiệu vị trí theo README kho bằng chứng. Metadata GIS, giá trị actual/expected và kết luận giữ nguyên. Hash bản gốc và bản đã sửa đường dẫn được phân biệt trong ARCHIVE.json; không coi đây là lượt chạy mới.

| Ca | Kết quả | Dấu hiệu kiểm chứng chính |
| --- | --- | --- |
| TC-01 | PASS | 1 GeoPackage, 2 lớp đúng tên/số đối tượng/CRS/extent, không có ERROR. |
| TC-02 | PASS | 20 × 20, NoData −9999, min/max 150,1253/300; RR03/INFO. Tham chiếu trực tiếp đếm 100/400 pixel thiếu. |
| TC-03 | PASS | 3/3 tệp có record. Tệp giữa B01/ERROR; tệp thứ ba RR03/INFO và vẫn có trong JSON. |
| TC-04 | PASS | Bản dẫn xuất: pixel (hàng 5, cột 0; gốc 0) được đổi thành 0, min trở thành 0; RR03 vẫn INFO. Dữ liệu gốc giữ nguyên. |
| TC-05 | PASS | 4 tệp, 9 record khớp tham chiếu đã chọn, gồm 6 lớp GPKG. Không dùng tên DEM trong manifest cũ để suy ra nguồn gốc. |
| TC-06 | PASS | 21/21 ca khớp trạng thái và tập mã quy tắc theo tệp trong bảng đáp án; 20 tệp GIS + 1 tệp không hỗ trợ; 25 record, 10 ERROR. Không diễn giải là độ chính xác 100% trên mọi dữ liệu. |
| HATU_PUBLIC | PASS | 5 tệp công khai/dẫn xuất công khai Hà Tu, 9 record. So số đối tượng, CRS, extent và các trường raster của band 1 với OGR/GDAL; không xác nhận ranh pháp lý hiện hành. |
| TC-07 | PASS | Cao Sơn chạy riêng sau khi chốt mã: 2 lớp, 12 mốc và 1 polygon, EPSG:3405, đúng extent E/N. Diện tích tính 514.925,5 m², số công bố 515.100 m²; chênh −174,5 m². Diện tích là đối chiếu tham chiếu, không phải trường CLI. |
| TC-08 V2 / V3 | PASS | Cặp SHP thiếu/có CRS đúng kỳ vọng; GeoPackage giữ cả lớp rỗng 0 đối tượng, không báo tệp hỏng. |
| TC-08 V1 / V4 | OUT OF SCOPE cho tính năng mở rộng | Đã chạy chẩn đoán: GeoJSON đảo trục đọc được nhưng không có luật báo vĩ độ >90°. Ảnh đối chứng và bản gài lỗi đều đọc được; oracle đếm B08 có 338.000 và 337.900 pixel hợp lệ. CLI chỉ thống kê band 1; không chấm PASS khả năng kiểm B08. |
| TC-09 | NOT RUN trong đợt này | Không chạy benchmark hiệu năng mới hoặc tái dựng lockfile; xem [VALIDATION.md](VALIDATION.md) cho bằng chứng trước đó. |

Tổng hợp: **10 nhóm đối chiếu có tiêu chí đạt; 73/73 phép đối chiếu** trong các nhóm đó. Đây là số phép so của bộ chạy này, không phải số unit test. Cả **12 lượt CLI** trả 0, có cặp JSON/HTML và bản sao đầu vào không đổi; mã thoát 0 chỉ xác nhận xử lý lô và ghi báo cáo, không có nghĩa mọi record không lỗi. Hai lượt chỉ chẩn đoán không được cộng vào 73 phép đối chiếu.
