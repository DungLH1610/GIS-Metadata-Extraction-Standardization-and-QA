# HaTuGis · Điều phối kiểm thử và ma trận truy vết

Xem [sơ đồ luồng nghiệm thu](uml/activity_test_acceptance.svg) ([PlantUML](uml/activity_test_acceptance.puml)), [kịch bản](TEST_SCENARIO.md), [yêu cầu](REQUIREMENTS.md) và [kết quả chạy](TEST_EXECUTION_REPORT.md). Hàng có nhiều ca không ngụ ý mỗi ca kiểm toàn bộ yêu cầu; mức dưới đây nói về phần đã đánh giá.

Ma trận dưới đây chỉ mô tả lượt nghiệm thu snapshot `4c6ae98` trong [bằng chứng lưu Git](validation/acceptance_20261221/EVIDENCE.json). Kết quả H023 (lockfile/90 unit test) và H020–H022 (benchmark) là các lượt riêng, không cộng vào 73 phép đối chiếu của lượt này.

## Cổng ra quyết định

1. **Phiên bản và môi trường:** không xác định được mã chạy, thiếu nguồn bắt buộc hoặc lỗi môi trường → BLOCKED, sửa điều kiện chạy rồi tạo lượt mới.
2. **Ba ca ưu tiên:** kiểm theo dữ liệu và oracle, không chỉ mã thoát. Nếu lỗi đọc layer, nhầm NoData hay dừng giữa lô → FAIL, khoanh vùng FR, lưu bằng chứng. Chưa mở rộng trước khi ba ca qua.
3. **Hồi quy và kiểm định:** chạy bộ có nhãn của dự án và Hà Tu v1; chạy Cao Sơn riêng sau khi chốt phiên bản. Nếu còn chênh lệch, xác định do chương trình, dữ liệu tham chiếu hay phạm vi trước khi kết luận. Sau sửa mã, tạo ID lượt mới và chạy lại ca lỗi cùng nhóm hồi quy liên quan.
4. **Phi chức năng:** xét độc lập với chức năng. Nếu benchmark chưa chạy, ghi NOT RUN; nếu chưa có ngưỡng được duyệt, nêu số đo, không tự tuyên bố đạt SLA. Điều kiện không áp dụng ghi OUT OF SCOPE, không tính PASS. Công bố kết quả có giới hạn, không tự gán “nghiệm thu toàn bộ”.

## Ma trận FR

| Yêu cầu | Ca đối chiếu | Kết quả và giới hạn |
| --- | --- | --- |
| FR-01 · Phân tuyến và duyệt lô | TC-03, TC-05, TC-06, HATU_PUBLIC | PASS trên các lô có thư mục con và bốn định dạng đã thử. Tệp không hỗ trợ tách riêng. |
| FR-02 · Metadata vector | TC-01, TC-05, HATU_PUBLIC, TC-07, TC-08 V3 | PASS phần tên lớp, số đối tượng, CRS, extent; không kiểm đủ mọi trường schema, hình học và thuộc tính. |
| FR-03 · Metadata raster | TC-02, TC-04, TC-05, HATU_PUBLIC | PASS trên kích thước, band count, CRS, min/max, NoData và các đối chiếu affine đã chạy; không suy rộng đến mọi raster xoay/xiên. |
| FR-04 · Chuẩn hóa JSON | TC-01–07, HATU_PUBLIC | PASS các giá trị đối chiếu đã đọc; trình đọc JSON của bộ thử từ chối NaN/Infinity. Chưa chạy trình xác thực toàn bộ JSON Schema trong lượt này. |
| FR-05 · QA vector | TC-06, TC-08 V2/V3 | PASS mã luật/mức tổng hợp theo mẫu. Không có yêu cầu gốc bắt phát hiện đảo trục tương đương TC-08 V1. |
| FR-06 · QA raster | TC-02/04/06, TC-08 V4 | PASS các ca band 1, kể cả 0 hợp lệ. NoData ở band 4 là chẩn đoán mở rộng, không chấm PASS. |
| FR-07 · Tổng hợp lô | TC-01, TC-03, TC-06 | PASS các bộ đếm đối chiếu ở TC-01/03; TC-06 phân biệt 20 tệp GIS, 1 không hỗ trợ và 25 record. |
| FR-08 · Cô lập lỗi | TC-03, TC-06 | PASS đối với dữ liệu lỗi được thử: record của tệp sau vẫn có. Không kết luận mọi kiểu crash đều được cô lập. |
| FR-09 · HTML tĩnh | 12 lượt CLI | PASS mức sinh HTML không rỗng. Không đánh giá lại bố cục, thứ tự badge và bảo toàn toàn bộ nội dung hiển thị. |
| FR-10 · Nguồn gốc | TC-05, HATU_PUBLIC, TC-07 | PARTIAL: có manifest tệp/hash ngoài CLI; không thử riêng cờ --provenance hay xác thực nguồn gốc theo tệp. |

## Ma trận NFR

| Yêu cầu | Ca hoặc bằng chứng | Quyết định |
| --- | --- | --- |
| NFR-01 · Độ đúng | TC-01–08 và HATU_PUBLIC | PASS trên 73 phép đối chiếu đã chọn; QA dùng đáp án, metadata dùng tham chiếu OGR/GDAL và hồ sơ. Không tuyên bố độc lập về thư viện chung hay tổng quát hóa toàn bộ. |
| NFR-02 · Độ bền | TC-03, TC-06 | PASS trên ca hỏng giữa lô và bộ hồi quy. |
| NFR-03 · Hiệu năng | TC-09 | NOT RUN trong lượt này. Xem số đo trước ở VALIDATION, không suy ra SLA. |
| NFR-04 · Tái lập | Snapshot + runtime + JSON/log/hash | PARTIAL: lưu được thông tin tái lập lượt chạy QGIS; không dựng lại môi trường hoặc lockfile trong lượt nghiệm thu này. Bằng chứng riêng H023 đã dựng từ lock, xem [DEVELOPMENT](DEVELOPMENT.md). |
| NFR-05 · Bảo toàn đầu vào, tương thích | Manifest trước/sau, 12 lượt CLI | PASS về tập tệp/hash trong điều kiện PAM tắt. JSON đọc nghiêm ngặt được; không đồng nghĩa kiểm đủ schema hoặc mọi chế độ PAM. |
| NFR-06 · Dễ dùng, cục bộ | CLI + HTML từ 12 lượt | PARTIAL: chạy cục bộ được trong môi trường có sẵn; chưa thử nghiệm với người dùng mới. |
| NFR-07 · Bảo trì, truy vết | Kịch bản + mã kiểm thử + log + ma trận | PARTIAL: có truy vết và hồi quy có đáp án; đợt này không đánh giá toàn bộ kiến trúc hay chạy lại bộ unit test. |

`PARTIAL` là mức bao phủ của một yêu cầu, không phải kết quả một ca riêng. Khi dùng báo cáo để nghiệm thu, dẫn đúng dòng yêu cầu và bằng chứng cụ thể tương ứng.
