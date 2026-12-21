# HaTuGis · Nhu cầu và yêu cầu hệ thống

**Trạng thái:** Bản tổng hợp để rà soát đồ án; không thay thế đặc tả đã có và không tự đặt ngưỡng nghiệm thu. Cập nhật đối chiếu ngày 21/12/2026 tại commit `ab2f489` trên nhánh review. Báo cáo nghiệm thu riêng dùng snapshot `4c6ae98`; không đổi mốc chạy lịch sử khi cập nhật tài liệu. Kết quả chạy ghi trong [VALIDATION.md](VALIDATION.md) là bằng chứng của đợt kiểm chứng đã lưu, không phải lượt chạy mới của tài liệu này.

**Căn cứ:** [Đặc tả phạm vi](../dac_ta_va_pham_vi.md), [mã nguồn và kiểm thử](CODE_INDEX.md), [hợp đồng JSON](SCHEMA.md), [sơ đồ UML](UML_GUIDE.md), [môi trường triển khai](DEVELOPMENT.md).

## 1. Bài toán và phạm vi

Cán bộ kỹ thuật GIS mỏ lộ thiên nhận nhiều tệp bản đồ và mô hình độ cao có cấu trúc, định dạng và nguồn gốc khác nhau. Trước khi dùng tiếp, họ cần biết tệp/lớp chứa gì, metadata có đầy đủ không và vấn đề nào cần người kiểm tra.

**Trong phạm vi:** dữ liệu GIS 2D/2.5D; Shapefile, GeoPackage, GeoJSON, GeoTIFF; xử lý theo lô qua CLI; metadata JSON chuẩn hóa và QA sơ bộ. HTML tĩnh là chức năng bổ trợ đã có, không thay thế JSON. Hà Tu là trường hợp ứng dụng; kiểm thử dữ liệu mỏ lộ thiên Việt Nam khác chỉ xác nhận trong phạm vi mẫu đã dùng.

**Ngoài phạm vi:** mỏ hầm lò, CAD/DWG, BIM, đám mây điểm, mô hình 3D đầy đủ, AI suy đoán ngữ nghĩa, GUI web đa người dùng. Công cụ ghi nhận CRS và lỗi; không tự sửa hình học, tự gán CRS chưa biết hay chuyển đổi hệ tọa độ. Kết quả QA không xác nhận hiện trạng pháp lý của ranh giới mỏ.

## 2. Business needs (BN)

| ID | Nhu cầu nghiệp vụ | Người hưởng lợi / giá trị | Truy vết |
| --- | --- | --- | --- |
| BN-01 | Rút ngắn công kiểm kê thủ công khi nhận một lô GIS không đồng nhất. | Cán bộ GIS nhận được một danh mục tệp/lớp, không phải mở từng tệp. | FR-01–FR-03, FR-07–FR-08; NFR-03 |
| BN-02 | Có siêu dữ liệu nhất quán để đối chiếu giữa các định dạng và tái sử dụng ở bước sau. | Người phân tích GIS có thể đọc bằng máy, biết trường nào chưa xác định và lần về nguồn. | FR-02–FR-04, FR-07, FR-10; NFR-01, NFR-05 |
| BN-03 | Phát hiện sớm các lỗi làm dữ liệu khó hoặc không thể sử dụng. | Cán bộ GIS biết tệp/lớp nào cần xem lại và lý do; lỗi cục bộ không chặn cả lô. | FR-05–FR-06, FR-08–FR-09; NFR-01–NFR-02 |
| BN-04 | Báo cáo và giải thích kết quả có thể kiểm tra lại. | Giảng viên/người phản biện có thể đối chiếu dữ liệu, quy tắc và kết quả; không nhầm chạy thành công với dữ liệu đạt QA. | FR-05–FR-10; NFR-04–NFR-07 |

## 3. Functional requirements (FR)

“Có” nghĩa là tìm thấy hành vi trong mã hiện tại và liên kết được với test hoặc tài liệu; không có nghĩa mọi dữ liệu thực tế đã được xác nhận.

| ID | Yêu cầu | Tiêu chí chấp nhận | Hiện trạng / bằng chứng |
| --- | --- | --- | --- |
| FR-01 | CLI phải nhận thư mục đầu vào và đường dẫn JSON; duyệt cả thư mục con và phân tuyến bốn định dạng hỗ trợ. | Lô hỗn hợp ở nhiều cấp: đọc đúng .shp/.gpkg/.geojson/.tif/.tiff; không xử lý sidecar như dataset độc lập; liệt kê tệp không hỗ trợ. | Có: [CLI](../src/cli.py), [batch](../src/batch_processor.py), [test batch](../tests/test_batch_processor.py). |
| FR-02 | Trích metadata vector: tên lớp, CRS, extent, kiểu hình học, danh sách trường và số đối tượng. | GeoPackage có hai lớp tên/số đối tượng khác nhau trả hai record đúng tên; SHP và GeoJSON được đọc theo cùng hợp đồng. | Có: [extractor](../src/extractors/vector.py), [test vector](../tests/test_vector_extractor.py); crosscheck đã lưu 3 tệp/8 lớp. |
| FR-03 | Trích metadata GeoTIFF: CRS, extent, độ phân giải, kích thước, số band, kiểu pixel, NoData và min/max của band 1. | Với raster biết trước thuộc tính, so sánh kết quả theo dung sai đã khai báo; raster xoay dùng bốn góc và độ dài hai vector pixel affine. | Có: [extractor](../src/extractors/raster.py), [test raster](../tests/test_raster_extractor.py), [test hồi quy](../tests/test_regressions.py); test crosscheck H018 đã đối chiếu gdalinfo trên affine xoay/xiên/identity/thiếu affine; xem [test đo lường](../tests/test_measurement.py). |
| FR-04 | Chuẩn hóa tên định dạng, đơn vị, kiểu hình học và đường dẫn về cấu trúc JSON phiên bản 1.0. | Kiểm tra các biến thể như GPKG/GTiff và giá trị chưa biết; JSON không có NaN/Infinity; phân biệt record thường với record lỗi. | Có: [normalizer](../src/normalizer.py), [test schema](../tests/test_schema.py). |
| FR-05 | Gắn kết quả QA vector theo lớp: CRS, hình học rỗng/không hợp lệ, kiểu hình học, thuộc tính/ID và tệp phụ Shapefile. | Mẫu gài lỗi phát đúng mã R01/RV01–RV06 tương ứng; lỗi lớp A không gán sang lớp B; lỗi đọc cấp tệp gắn đúng phạm vi. | Có: [checker](../src/quality/vector.py), [test QA vector](../tests/test_vector_quality_checker.py). Cột/ID bắt buộc phụ thuộc cấu hình lớp; CLI chưa nhận cấu hình tùy chỉnh. |
| FR-06 | Gắn kết quả QA raster: CRS, georeference, độ phân giải, NoData/NaN và ảnh phẳng. | Phân biệt NoData với số 0 hợp lệ; 100% NoData báo ERROR; ngưỡng hiện hành xét trên tỷ lệ trước làm tròn; min/max dùng pixel hợp lệ trong phần QA. | Có: [checker](../src/quality/raster.py), [test QA raster](../tests/test_raster_quality_and_report.py). QA đọc cửa sổ tối đa 512×512 và tổng hợp toàn ảnh; [test cửa sổ](../tests/test_raster_windows.py) kiểm biên/ngưỡng/lỗi đọc. Checker có tỷ lệ NoData riêng; batch chỉ nhận khối quality, không có trường tỷ lệ riêng. |
| FR-07 | Xuất báo cáo JSON gồm danh sách record và tổng hợp lô; phân biệt số tệp, số record và số record lỗi. | JSON đọc được và khớp schema; total_records = vector_records + raster_records + error_records; GPKG nhiều lớp có thể làm số record lớn hơn số tệp. | Có: [batch schema](../schemas/batch.schema.json), [test schema](../tests/test_schema.py). |
| FR-08 | Ghi nhận lỗi cục bộ và tiếp tục đọc các tệp hợp lệ còn lại; báo lỗi vận hành tách biệt. | Đặt TIFF hỏng giữa hai tệp hợp lệ: lỗi được ghi vào JSON và tệp sau vẫn xuất hiện. Thư mục nguồn không hợp lệ trả mã 1; xử lý lô thành công có thể trả 0 dù có ERROR dữ liệu. | Có: [batch/CLI test](../tests/test_batch_processor.py), [test tương thích](../tests/test_entrypoints.py). |
| FR-09 | Khi có cờ --html, sinh HTML tĩnh từ kết quả lô, hiển thị trạng thái và mã quy tắc. | JSON và HTML cùng được tạo; kiểm tra badge và dữ liệu văn bản hiển thị an toàn; HTML mở cục bộ. | Có, bổ trợ: [HTML generator](../src/reports/html.py), [test HTML/CLI](../tests/test_raster_quality_and_report.py). |
| FR-10 | Ghi đường dẫn và nguồn gốc dataset để đối chiếu lại. | Chạy với --provenance và xác nhận nhãn thống nhất trong lô; chạy không có cờ và ghi rõ giá trị mặc định không phải bằng chứng nguồn gốc. | Có ở cấp lô. CLI chưa nhập provenance.csv hay URL theo tệp; [context mã nguồn](../src/CONTEXT.md). |

## 4. Non-functional requirements (NFR)

| ID | Thuộc tính / yêu cầu | Cách đo hoặc điều kiện chấp nhận | Bằng chứng / giới hạn |
| --- | --- | --- | --- |
| NFR-01 | **Độ đúng:** metadata và QA phải phù hợp nguồn đối chiếu trong phạm vi tính năng cam kết. | Đối chiếu theo trường/layer và dung sai; báo số đúng/tổng, ca thiếu nguồn và precision/recall theo mã quy tắc khi có nhãn độc lập. | H016/H020: vector 40/40, raster 14/14 trên 5 tệp; nguồn Tầng 3 thiếu ở đường dẫn script lúc đó. [Nghiệm thu riêng](TEST_EXECUTION_REPORT.md) có 73 phép đối chiếu, gồm nguồn ngoài repo Hà Tu/Cao Sơn; không suy rộng thành 100% mọi dữ liệu. |
| NFR-02 | **Độ bền:** lỗi một tệp không làm mất kết quả các tệp không liên quan trong lô. | Kiểm tra thật bằng tập đường dẫn đầu vào độc lập và kết quả có record, gồm cả ca lỗi giữa lô; không lấy duy nhất mã thoát hoặc số đo cố định. | Có test tệp hỏng/hồi quy; VALIDATION lưu kiểm độ phủ các lượt. H019 đã sửa khóa tương thích crash_isolation_pct thành độ phủ tệp tối thiểu của các lượt hoàn tất; không coi đó là xác suất chống mọi crash. |
| NFR-03 | **Hiệu năng:** đo thời gian và đỉnh RAM với lô đại diện. | Chạy ít nhất trên lô 10/100/500 tệp và một DEM thực; ghi runtime, cấu hình máy, cách kiểm soát tải nền/cache, số lần chạy và trung vị. Không đặt SLA khi chưa duyệt baseline. | H020 đo lô 10/100/500 và DEM; H021–H022 đo QA theo cửa sổ 512×512. Giới hạn mảng NumPy không giới hạn RAM driver/cache GDAL; chưa kiểm soát cache OS/tải nền hoặc chốt SLA. |
| NFR-04 | **Tái lập:** có thể dựng lại môi trường và chạy CLI/test trên nền tảng đã công bố. | Ghi phiên bản Python/GDAL/NumPy, hệ điều hành, câu lệnh và kết quả; phân biệt kiểm chứng recipe với tái dựng từ lockfile. | QGIS, Conda từ recipe và prefix mới từ lock win-64 đều đạt 90/90 test, 0 skip. H023: 71/71 URL/build/checksum khớp khi dựng offline từ cache; dùng lại .devtools đã ghim. Xem [bằng chứng lock](validation/2026-12-21-lock.json). |
| NFR-05 | **Tương thích và toàn vẹn:** ghi đầu ra theo schema, không sửa nội dung nguồn GIS khi chạy. | Kiểm hash tệp nguồn và kê sidecar trước/sau trong bản sao thử; dùng thư mục đầu ra riêng; kiểm schema với JSON sinh thật. | Có schema/test hợp đồng; lượt nghiệm thu riêng kiểm 53 nguồn và bản sao đầu vào không đổi khi tắt PAM. Chưa xác nhận mọi cấu hình GDAL/PAM. |
| NFR-06 | **Dễ sử dụng và chạy cục bộ:** có trợ giúp CLI và thông báo lỗi đủ để người dùng hành động. | Người mới chạy được --help, xử lý một lô mẫu và mở HTML cục bộ sau khi chuẩn bị môi trường; không cần dịch vụ web để xử lý dữ liệu. | Có [README](../README.md), [hướng dẫn môi trường](DEVELOPMENT.md) và [UML](UML_GUIDE.md); chưa đo với người dùng mới. |
| NFR-07 | **Dễ bảo trì và truy vết:** mã tách trách nhiệm, test hồi quy giữ tương thích CLI/API, thí nghiệm có nguồn đối chiếu. | Review theo module; lưu commit, phiên bản dữ liệu, lệnh, test, kết quả và ca chưa kiểm; không dùng kết quả tham chiếu như kết quả của mã sinh viên. | Có chỉ mục, schema, lịch sử và runner; cần chốt bộ nghiệm thu độc lập cho các phần còn thiếu. |

## 5. Thứ tự nghiệm thu đề xuất

1. **Ba ca nhỏ:** GeoPackage hai lớp khác nhau; GeoTIFF chứa NoData và pixel 0 hợp lệ; lô có TIFF hỏng giữa hai tệp hợp lệ. Chốt expected output trước khi chạy; ghi hash đầu vào, runtime, lệnh, JSON thực tế và kết luận từng FR.
2. **Dữ liệu thực:** dùng đúng nguồn đã ghi trong manifest; hai gói Hà Tu v1/v2 hiện nằm cạnh repo, phải cung cấp riêng khi chuyển máy. Không dùng file tự sinh thay thế. Khi đối chiếu tọa độ, kiểm CRS, thứ tự trục và ít nhất một điểm hoặc extent, không chỉ diện tích.
3. **Phi chức năng:** kiểm không thay đổi nguồn/sidecar, chạy benchmark riêng và dùng bằng chứng H023 cho lockfile; nếu kiểm khả năng tải gói trên máy mới, cần lượt cài riêng có mạng. Chỉ chốt giới hạn thời gian/RAM sau khi có phép đo lặp ở môi trường đã xác định.
