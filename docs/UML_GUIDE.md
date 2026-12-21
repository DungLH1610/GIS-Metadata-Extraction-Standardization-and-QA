# Sơ đồ UML HaTuGis

Bộ sơ đồ mô tả **hiện trạng** của mã nguồn trên nhánh `review/reorganize-code`, đối chiếu tới `ab2f489` (21/12/2026), gồm đọc raster theo cửa sổ và kiểm chứng lockfile H023. Sơ đồ nghiệm thu mô tả quy trình kiểm thử, không tự chứng nhận kết quả. Không mô tả ứng dụng 3DCloud, giao diện chạy GIS hay hệ thống máy chủ chưa có trong mã. Mỗi sơ đồ có bản PlantUML để sửa và SVG để đọc/chèn vào báo cáo.

| Sơ đồ | Tình huống đọc | Vị trí đối chiếu |
| --- | --- | --- |
| [Triển khai](uml/deployment.svg) · [PUML](uml/deployment.puml) | Chương trình chạy ở đâu và đọc/ghi gì? | [DEVELOPMENT.md](DEVELOPMENT.md), [environment.yml](../environment.yml) |
| [Thành phần](uml/component.svg) · [PUML](uml/component.puml) | Module nào chịu trách nhiệm nào? | [Chỉ mục mã nguồn](CODE_INDEX.md) |
| [Thiết lập](uml/activity_install.svg) · [PUML](uml/activity_install.puml) | Chuẩn bị môi trường chạy CLI | [DEVELOPMENT.md](DEVELOPMENT.md) |
| [Vận hành batch](uml/activity_run_batch.svg) · [PUML](uml/activity_run_batch.puml) | Chạy theo lô và xử lý tệp lỗi | [batch_processor.py](../src/batch_processor.py), [cli.py](../src/cli.py) |
| [Tuần tự xuất báo cáo](uml/sequence_batch_export.svg) · [PUML](uml/sequence_batch_export.puml) | Trình tự gọi và thời điểm ghi JSON/HTML | [cli.py](../src/cli.py), [reports/html.py](../src/reports/html.py) |
| [Vector](uml/activity_vector_metadata_qa.svg) · [PUML](uml/activity_vector_metadata_qa.puml) | Trích xuất và gắn QA theo layer | [extractors/vector.py](../src/extractors/vector.py), [quality/vector.py](../src/quality/vector.py) |
| [Raster](uml/activity_raster_metadata_qa.svg) · [PUML](uml/activity_raster_metadata_qa.puml) | Trích xuất GeoTIFF và kiểm tra NoData | [extractors/raster.py](../src/extractors/raster.py), [quality/raster.py](../src/quality/raster.py) |
| [Nghiệm thu](uml/activity_test_acceptance.svg) · [PUML](uml/activity_test_acceptance.puml) | Chuẩn bị, chấm ca thử và phân biệt phạm vi | [Kịch bản](TEST_SCENARIO.md), [ma trận FR/NFR](TEST_TRACEABILITY.md), [báo cáo chạy](TEST_EXECUTION_REPORT.md) |

## Cách đọc kết quả

- Vector có thể sinh nhiều bản ghi từ một tệp; raster sinh một bản ghi mỗi tệp. `total_files_scanned` đếm tệp hỗ trợ, còn `total_records` đếm bản ghi.
- Raster kiểm tra band 1 theo cửa sổ tối đa 512×512 và tổng hợp toàn ảnh; cache/driver GDAL vẫn dùng thêm RAM. Giá trị 0 không mặc định là NoData. Tỷ lệ NoData riêng của checker không phải trường top-level của bản ghi batch.
- CLI trả 0 khi đã xử lý và lưu báo cáo, kể cả khi trong báo cáo có bản ghi lỗi. Xem [hợp đồng JSON](SCHEMA.md) và `quality.checks` để đánh giá dữ liệu.
- SVG chỉ kiểm chứng việc xuất sơ đồ; không phải kết quả kiểm thử độc lập của pipeline GIS.

Để dựng lại từ thư mục `code`: chạy `java -jar <plantuml.jar> -charset UTF-8 -failfast2 -tsvg docs/uml`. Đợt cập nhật dùng PlantUML **1.2024.3**, Java **21.0.10**, layout Smetana khai báo trong từng PUML. SVG là bản sinh từ PUML; sửa nguồn rồi dựng lại cả cặp, không chỉnh riêng ảnh. Xem [README](../README.md) cho cú pháp vận hành thực tế.
