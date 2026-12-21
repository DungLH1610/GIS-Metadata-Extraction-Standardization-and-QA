# Context tài liệu

Cập nhật 2026-12-21, H025. Chỉ mở tài liệu liên quan đến tác vụ.

| Cần biết | Đọc tiếp |
| --- | --- |
| Yêu cầu và giới hạn | [REQUIREMENTS.md](REQUIREMENTS.md) |
| Chuẩn bị nguồn, kịch bản và mẫu kết quả | [TEST_SCENARIO.md](TEST_SCENARIO.md) |
| Kết quả nghiệm thu đã chạy | [TEST_EXECUTION_REPORT.md](TEST_EXECUTION_REPORT.md) |
| Ánh xạ yêu cầu với kết quả | [TEST_TRACEABILITY.md](TEST_TRACEABILITY.md) |
| Kiến trúc, quy trình và 8 cặp PUML/SVG | [UML_GUIDE.md](UML_GUIDE.md) |
| Code/test theo symbol | [CODE_INDEX.md](CODE_INDEX.md) |
| Runtime và số đo từng đợt | [VALIDATION.md](VALIDATION.md), [DEVELOPMENT.md](DEVELOPMENT.md) |
| Bằng chứng và cách tái lập nghiệm thu | [README kho bằng chứng](validation/acceptance_20261221/README.md) |

Tài liệu hiện hành rà theo ab2f489; bằng chứng nghiệm thu thuộc snapshot 4c6ae98. 90 unit test, 73 đối chiếu nghiệm thu và benchmark là các phạm vi riêng, không cộng dồn. Nguồn GIS nghiệm thu nằm ngoài repository, cần cấp riêng khi clone.

Không đọc hàng loạt JSON/HTML/log; mở đúng case khi cần kiểm tra. H028 chỉ chuẩn hóa đường dẫn máy trong kho acceptance, giữ metadata GIS/kết quả; manifest phân biệt hash trước/sau. Script trong đó có tác động khi import, không phải unit test. Giữ bằng chứng lịch sử, ghi lô mới vào thư mục mới. Khi sửa UML, sửa PUML rồi sinh lại SVG; cập nhật HISTORY cùng commit.
