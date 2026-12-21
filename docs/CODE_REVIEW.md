# Rà soát code ngày 2026-12-21

Mốc: `a7735d7`. Đọc 8 module lõi, 5 file unit test; kiểm tra các luồng sinh/chấm dữ liệu và tái lập báo cáo liên quan. **CR-01–CR-07 đã sửa trên nhánh review; mô tả bên dưới lưu lại hiện tượng ở mốc ban đầu.** P1: ưu tiên cao vì có thể bỏ lỗi QA hoặc xuất metadata vị trí sai; P2: cần xử lý tiếp.

Sau đó code được tổ chức lại trên nhánh `review/reorganize-code`; link bên dưới đã cập nhật sang implementation mới, số dòng bên dưới là vị trí tại thời điểm phát hiện, tra theo symbol khi sửa. Kết quả 41 test dưới đây thuộc lần review ban đầu; suite hiện có 90 test (xem [REORGANIZATION.md](REORGANIZATION.md)).

## Kết quả xác minh

- Lệnh: `& (Get-Command python-qgis-ltr.bat -ErrorAction Stop).Source -B -X utf8 -m unittest discover -s tests -v`.
- Runtime đo được: Python **3.12.16**, GDAL **3.13.3**, NumPy **2.5.4**. **41/41 PASS, 0 skip**. GDAL có cảnh báo geometry từ fixture; suite vẫn thành công.
- Tạo JSON mới bằng `BatchMetadataProcessor('data/03_error_cases')`, chấm với CSV đáp án: **21/21** khớp, TP=23, FP=0, TN=2, FN=0, precision/recall **100%** trên bộ này.
- Các ca bổ sung dùng dữ liệu nhỏ trong `TemporaryDirectory`; CR-01 dùng fault injection ở kết quả checker. Không ghi đè fixture hoặc báo cáo đã lưu. Các probe là kiểm tra một lần, chưa được thêm vào suite.
- Không chạy lại benchmark/crosscheck/Tầng 3; không suy rộng PASS của 41 test thành bảo đảm mọi đầu vào GIS đều đúng.

## CR-01 — P1: lỗi QA cấp tệp bị bỏ khi ghép layer

**Đã sửa 2026-12-21:** Lỗi cấp tệp được sao chép tới mọi layer; batch đếm đúng ERROR.

Vị trí: [quality/vector.py](../src/quality/vector.py), `apply_to_records`, dòng 317–326.

`check()` trả lỗi cấp tệp với `layer_name=None`, nhưng `qa_by_layer` loại mọi kết quả không có layer. Nếu metadata đã đọc được rồi QA lỗi, record giữ quality cũ, có thể không có cảnh báo và được báo PASS.

Tái hiện: đọc một GPKG hợp lệ, thay kết quả `checker.check()` bằng `[checker._build_error_result('B01', 'ERROR', 'simulated QA read failure')]`, rồi gọi `apply_to_records(raw_records)`. Quan sát `quality.checks=[]` thay vì B01/ERROR.

Hướng xử lý: truyền lỗi QA cấp tệp vào các record liên quan hoặc chuyển thành lỗi batch rõ ràng; thêm regression test cho lỗi xảy ra sau bước extract.

## CR-02 — P1: có CRS nhưng thiếu GeoTransform vẫn PASS

**Đã sửa 2026-12-21:** Đọc GeoTransform nullable độc lập CRS; affine thiếu => extent/resolution None. Affine identity khai báo tường minh vẫn hợp lệ. Chưa chuyển GCP/RPC sang affine.

Vị trí: [extractors/raster.py](../src/extractors/raster.py), dòng 148–168; [quality/raster.py](../src/quality/raster.py), dòng 100–113.

Cả hai module chỉ nhận thiếu georeference khi transform mặc định **và** không có CRS. CRS không cung cấp vị trí pixel. GeoTIFF chỉ gán projection, không gán GeoTransform, bị chấp nhận và xuất extent theo tọa độ pixel như tọa độ bản đồ.

Tái hiện: tạo Float32 2×3 với giá trị 0..5, EPSG:32648, không gọi `SetGeoTransform`. GDAL đọc transform nullable được `None`; checker trả PASS, `missing_georeference=False`, extractor trả extent `(0, 0, 2, 3)`.

Hướng xử lý: kiểm tra sự hiện diện georeference độc lập với CRS, thống nhất extractor/checker và bổ sung test CRS-only; nếu hỗ trợ GCP/RPC phải có chính sách rõ ràng.

## CR-03 — P2: extent raster xoay bị tính sai

**Đã sửa 2026-12-21:** Dùng bốn góc affine và độ dài hai vector pixel qua src/spatial.py, kể cả xoay 90 độ.

Vị trí: [extractors/raster.py](../src/extractors/raster.py), dòng 164–169; cùng giả định độ phân giải trong [quality/raster.py](../src/quality/raster.py).

Công thức extent bỏ qua `gt[2]`/`gt[4]` và chỉ xét hai góc. Với affine có xoay/shear, bbox không bao trọn raster; resolution cũng chỉ dùng các thành phần trên đường chéo.

Tái hiện: raster width=2, height=3, `gt=(100, 2, 1, 200, 0.5, -3)`. Kết quả `(xmin,ymin,xmax,ymax)=(100,191,104,200)`; biến đổi đủ bốn góc cho `(100,191,107,201)`.

Hướng xử lý: tính bốn góc bằng đủ sáu hệ số affine, lấy min/max; thống nhất định nghĩa pixel resolution với checker. Thêm test rotated/sheared raster.

## CR-04 — P2: thiếu hẳn cột bắt buộc nhưng QA báo PASS

**Đã sửa 2026-12-21:** Thiếu cột bắt buộc hoặc ID báo RV04/ERROR trước khi lặp feature; không tăng số ô NULL/trùng ID. Áp dụng cả layer rỗng.

Vị trí: [quality/vector.py](../src/quality/vector.py), `_evaluate_layer`, dòng 147–170.

RV04/RV05 chỉ chạy khi tên cột tồn tại. Cấu hình yêu cầu cột bị bỏ qua nếu schema thiếu cột, khiến PASS không phản ánh việc chưa kiểm tra được yêu cầu nghiệp vụ.

Tái hiện: GPKG layer `haul_roads`, một LineString hợp lệ, EPSG:32648, không tạo cột thuộc tính. Truyền `required_fields=['road_id','status']`, `id_field='road_id'`: kết quả PASS, checks rỗng.

Hướng xử lý: kiểm tra cột bắt buộc/ID trước khi lặp feature; xác định mã luật cho thiếu cột và bổ sung test. Không nhập nhằng số cột thiếu với số giá trị NULL nếu chưa chốt hợp đồng.

## CR-05 — P2: làm tròn NoData gây báo ảnh rỗng sai

**Đã sửa 2026-12-21:** Dùng số pixel và tỷ lệ chưa làm tròn để phân loại; trường nodata_ratio vẫn làm tròn 2 chữ số theo API cũ.

Vị trí: [quality/raster.py](../src/quality/raster.py), dòng 170–181.

Tỷ lệ được làm tròn hai chữ số trước khi so ngưỡng. Ảnh vẫn còn pixel hợp lệ có thể bị phân loại 100% NoData/ERROR; gần ngưỡng warning cũng có sai lệch tương tự.

Tái hiện: raster 200×200, 39.999 pixel bằng NoData `-9999`, một pixel bằng `10`. Tỷ lệ thật **99,9975%**, giá trị báo cáo **100,0%**, RR03 **ERROR**; RR04 WARNING cũng xuất hiện vì chỉ còn một giá trị hợp lệ. RR03 phải là WARNING theo ngưỡng 90%, không phải kết luận ảnh rỗng.

Hướng xử lý: dùng số đếm chính xác để xác định toàn NoData và tỷ lệ chưa làm tròn để so ngưỡng; chỉ làm tròn khi hiển thị. Test cận 100% và cận ngưỡng warning.

## CR-06 — P2: mã thiếu CRS khác nhau giữa extractor và checker

**Đã sửa 2026-12-21:** Extractor và batch cùng dùng R01.

Vị trí: [extractors/vector.py](../src/extractors/vector.py), dòng 193; [quality/vector.py](../src/quality/vector.py), nhánh R01.

API extractor xuất `V01`, trong khi checker và bộ luật dùng `R01`. Batch thường thay quality nên che sai lệch này; người gọi extractor trực tiếp nhận mã khác.

Tái hiện: tạo Shapefile Point không gán CRS, đủ `.shp/.shx/.dbf`. Extractor trả `V01`; checker trả `RV06` (thiếu `.prj`) và `R01`.

Hướng xử lý: thống nhất mã R01 và test cả API trực tiếp lẫn pipeline batch.

## CR-07 — P2: báo cáo crash isolation ghi cứng

**Đã sửa 2026-12-21:** MISSING không tính TN; độ phủ tính từ số ca có kết quả. Crash isolation ghi chưa đo vì evaluator chỉ đọc JSON.

Vị trí: [evaluate_error_cases.py](../scripts/evaluate_error_cases.py), dòng 81–82 và 130.

Báo cáo luôn ghi crash isolation 100% / xử lý 21/21, không dựa trên số ca có kết quả. Ca sạch bị thiếu còn được cộng TN vì hai tập rule đều rỗng. Script chỉ đọc JSON đã lưu, không chứng minh tiến trình hiện tại chạy hoàn tất.

Tái hiện: gán `ACTUAL_JSON` tới JSON có `datasets=[]`, `unsupported_files=[]`, giữ CSV 21 ca, ghi summary vào thư mục tạm. Báo cáo đồng thời ghi **0/21 khớp** và **100% crash isolation / 21/21 đã xử lý**.

Hướng xử lý: đếm MISSING riêng, kiểm tra coverage theo từng ca và chỉ công bố crash isolation khi có bằng chứng chạy tương ứng. Test cả báo cáo rỗng/thiếu ca. Precision/recall vừa chạy đạt 100% không loại bỏ lỗi đo lường này.

## Khoảng trống tái lập và tài liệu

- H012 đã thêm recipe `environment.yml`, runtime.json, công cụ ghim và runner kiểm tra; runtime QGIS đã xác minh. H017 đã tạo Conda mới đạt 74/74 test và xuất lockfile Windows 64-bit; xem [DEVELOPMENT.md](DEVELOPMENT.md).
- Thiếu `data/ha_tu_gis_pilot_v1/`; chưa thể tái lập toàn bộ Tầng 3/crosscheck từ checkout này. Báo cáo cũ vẫn được giữ nguyên.
- H013 bổ sung JSON Schema và test cho record thô/chuẩn hóa/lỗi batch. Template gốc giữ làm ví dụ thô; ví dụ chuẩn hóa riêng tại `schemas/normalized.example.json`. Xem [SCHEMA.md](SCHEMA.md).
- H021 chuyển raster QA sang cửa sổ tối đa 512×512, giữ nguyên kết quả trên 216 trường hợp pixel và 66 record pipeline. Mảng NumPy được giới hạn; cache/driver GDAL vẫn ảnh hưởng RAM tổng. Số đo trước/sau lưu riêng tại [VALIDATION.md](VALIDATION.md).
- `provenance.csv` của bộ realistic dùng tên DEM khác file hiện có; chi tiết tại [data/CONTEXT.md](../data/CONTEXT.md).

Trạng thái xác minh 2026-12-21: CR-01–CR-07 đã sửa; 10 test hồi quy mới trong [test_regressions.py](../tests/test_regressions.py). Chi tiết hành vi thay đổi và kiểm chứng nằm trong [HISTORY.md](../HISTORY.md), mục H005. Môi trường đã tái lập; các giới hạn nguồn dữ liệu/RAM nêu trên vẫn cần theo dõi. H015–H020 sửa phép đo RAM Windows, crosscheck affine và tỷ lệ benchmark ghi cứng; kết quả/phạm vi tại [VALIDATION.md](VALIDATION.md).

H023 đã tái tạo prefix từ lockfile, 71/71 gói khớp, 90/90 test đạt. H024 rà toàn bộ danh sách diff của nhánh với main, đối chiếu 84 chữ ký cũ và parser CLI, giữ nguyên 41 thân test gốc. So 66 record ở runtime mới có 15 khác biệt thuộc CR-02/CR-04/CR-05 đã ghi nhận, không có khác biệt chưa giải thích trong mẫu này. [Hướng dẫn review](REORGANIZATION.md) liệt kê thứ tự commit và giới hạn; [bằng chứng](validation/2026-12-21-review.json) giữ chi tiết so sánh. Crosscheck vector Markdown còn dùng đường dẫn log mặc định khi override cấu hình; lưu ý khi diễn giải báo cáo thử ở workspace khác.

## Cập nhật H025

Đã rà requirements/test/UML theo code ab2f489 và lưu bằng chứng nghiệm thu snapshot 4c6ae98. Nguồn nghiệm thu được xác minh ở hai thư mục ngoài repository; đường dẫn trong data vẫn thiếu. Tra [báo cáo](TEST_EXECUTION_REPORT.md) để phân biệt nghiệm thu, unit test và crosscheck lịch sử. Code ứng dụng không đổi trong đợt này.
