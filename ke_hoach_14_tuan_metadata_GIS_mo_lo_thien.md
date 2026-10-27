# Đề tài tốt nghiệp cử nhân

## Xây dựng công cụ tự động trích rút, chuẩn hóa metadata và đánh giá sơ bộ chất lượng dữ liệu GIS phục vụ mỏ lộ thiên

---

## 1. Phát biểu bài toán

Trong các bài toán quản lý, khảo sát và khai thác mỏ lộ thiên, dữ liệu không gian thường được lưu trữ dưới nhiều định dạng khác nhau như Shapefile, GeoPackage, GeoJSON và GeoTIFF. Các bộ dữ liệu này có thể chứa thông tin về ranh giới mỏ, tầng khai thác, đường vận tải, bãi thải, kho chứa, điểm đo khảo sát, lỗ khoan, mô hình số độ cao và các lớp dữ liệu phụ trợ khác.

Trong thực tế, metadata của các bộ dữ liệu GIS thường không đồng nhất, thiếu thông tin, sai hệ tọa độ, thiếu mô tả trường dữ liệu hoặc tồn tại các lỗi hình học. Việc kiểm tra thủ công từng tệp bằng các phần mềm GIS gây mất thời gian và khó áp dụng khi số lượng dữ liệu lớn.

Đề tài đặt ra bài toán xây dựng một mô-đun phần mềm có khả năng:

1. Tự động quét một thư mục hoặc tập dữ liệu GIS của mỏ lộ thiên.
2. Nhận dạng định dạng dữ liệu.
3. Trích rút các thông tin metadata quan trọng.
4. Chuẩn hóa metadata về một cấu trúc thống nhất.
5. Thực hiện một số phép kiểm tra chất lượng dữ liệu cơ bản.
6. Tổng hợp kết quả thành báo cáo để người dùng nhanh chóng đánh giá tình trạng của bộ dữ liệu GIS.

Đề tài **chỉ tập trung vào dữ liệu GIS phục vụ mỏ lộ thiên**. Dữ liệu mỏ hầm lò, mô hình địa chất 3D, CAD/BIM, solid model và các định dạng chuyên dụng của phần mềm khai khoáng không nằm trong phạm vi bắt buộc và được xem là hướng phát triển sau.

---

## 2. Mục tiêu của đề tài

### 2.1. Mục tiêu chính

Xây dựng được một công cụ phần mềm thử nghiệm có khả năng tự động trích rút và chuẩn hóa metadata của một số loại dữ liệu GIS thường gặp trong bài toán mỏ lộ thiên.

### 2.2. Mục tiêu cụ thể

Công cụ cần hỗ trợ tối thiểu:

- Shapefile (`.shp`)
- GeoPackage (`.gpkg`)
- GeoJSON (`.geojson`)
- GeoTIFF (`.tif`, `.tiff`)

Các thông tin cần trích rút gồm:

### Đối với dữ liệu vector

- tên dataset/layer;
- định dạng;
- loại hình học;
- có/không có tọa độ Z;
- hệ tọa độ và mã EPSG nếu xác định được;
- đơn vị tọa độ;
- bounding box;
- số lượng đối tượng;
- danh sách trường thuộc tính;
- kiểu dữ liệu của từng trường;
- số lượng giá trị NULL;
- một số thống kê cơ bản;
- geometry rỗng;
- geometry không hợp lệ;
- thiếu hoặc không xác định được CRS.

### Đối với dữ liệu raster

- kích thước raster;
- số lượng band;
- kiểu dữ liệu pixel;
- hệ tọa độ;
- bounding box;
- độ phân giải pixel;
- NoData;
- min/max;
- thống kê cơ bản;
- thiếu georeference hoặc CRS.

### Đầu ra

Metadata được chuẩn hóa về cấu trúc thống nhất, tối thiểu ở dạng:

- JSON;
- báo cáo HTML hoặc giao diện trực quan đơn giản.

---

## 3. Kiến trúc phần mềm đề xuất

```text
                  Thư mục dữ liệu GIS
                          |
                          v
                 Bộ quét dữ liệu
                          |
                 Nhận dạng định dạng
                          |
              +-----------+-----------+
              |                       |
              v                       v
          Vector Reader           Raster Reader
          GDAL / OGR                 GDAL
              |                       |
              +-----------+-----------+
                          |
                          v
              Metadata Normalization
                          |
                          v
                Data Quality Checks
                          |
                          v
              Mining GIS Metadata
                          |
                +---------+---------+
                |                   |
                v                   v
               JSON             HTML / UI
```

Công nghệ đề xuất:

- Python;
- GDAL/OGR;
- GeoPandas/Shapely nếu cần;
- PyProj;
- QGIS dùng để kiểm tra độc lập kết quả;
- JSON cho metadata chuẩn hóa.

---

# 4. Phạm vi dữ liệu mỏ lộ thiên

Các lớp dữ liệu được ưu tiên trong đề tài:

| Nhóm dữ liệu | Kiểu dữ liệu đề xuất |
|---|---|
| Ranh giới khu mỏ | Polygon |
| Ranh giới moong | Polygon |
| Tầng khai thác/bench | Polygon hoặc LineStringZ |
| Đường vận tải | LineString/LineStringZ |
| Bãi thải | Polygon |
| Kho chứa/stockpile | Polygon |
| Điểm khảo sát | Point/PointZ |
| Lỗ khoan/lỗ nổ | Point/PointZ |
| DEM/DTM | GeoTIFF |
| Orthophoto | GeoTIFF |

Không bắt buộc phải có đầy đủ tất cả các lớp trên trong một dataset.

---

# 5. Chiến lược dữ liệu

Đề tài nên sử dụng ba mức dữ liệu.

## 5.1. Dữ liệu mô phỏng hoàn toàn

Đây là dữ liệu do sinh viên chủ động tạo bằng Python hoặc QGIS.

Ví dụ:

```text
Synthetic_OpenPit/
├── mine_boundary.gpkg
├── pit_boundary.gpkg
├── benches.gpkg
├── haul_roads.gpkg
├── blast_holes.gpkg
├── stockpiles.gpkg
└── dem.tif
```

### Có thể dùng cho

- kiểm thử chức năng đọc file;
- kiểm thử nhận dạng format;
- kiểm thử schema;
- kiểm thử CRS;
- kiểm thử geometry;
- kiểm thử thống kê thuộc tính;
- unit test;
- kiểm thử metadata chuẩn hóa;
- tạo các trường hợp lỗi có kiểm soát.

### Ưu điểm

- biết chính xác ground truth;
- có thể tạo tự động;
- không phụ thuộc dữ liệu doanh nghiệp;
- thích hợp cho kiểm thử lặp lại.

---

## 5.2. Dữ liệu giống thật / bán mô phỏng

Dữ liệu này cần gần với cấu trúc dữ liệu sản xuất hơn nhưng không nhất thiết phải lấy từ một mỏ đang hoạt động.

Có thể tạo bằng cách:

1. sử dụng DEM địa hình thực;
2. tạo một khu vực giả lập moong mỏ;
3. số hóa hoặc sinh tự động các bench;
4. tạo mạng đường vận tải;
5. tạo các điểm khảo sát và lỗ khoan;
6. bổ sung thuộc tính tương tự dữ liệu khai thác thực;
7. chủ động đưa vào một số lỗi.

Ví dụ:

```text
haul_road
    road_id
    width
    slope
    status

bench
    bench_id
    elevation
    material
    status

blast_hole
    hole_id
    depth
    diameter
    elevation
```

### Bắt buộc nên dùng cho

- kiểm thử tích hợp;
- kiểm thử toàn bộ pipeline;
- đánh giá metadata trên dữ liệu có cấu trúc phức tạp;
- đánh giá thời gian xử lý;
- kiểm tra tính phù hợp với bài toán mỏ lộ thiên.

---

## 5.3. Dữ liệu thật hoặc dữ liệu GIS công khai

Không nhất thiết phải có dữ liệu sản xuất thực của doanh nghiệp.

Có thể sử dụng:

- DEM công khai;
- dữ liệu địa hình;
- dữ liệu đường;
- dữ liệu địa chính hoặc ranh giới công khai;
- dữ liệu GIS từ các nguồn open data;
- dữ liệu mỏ đã được công khai nếu tìm được.

### Nên dùng cho

- kiểm tra khả năng làm việc với dữ liệu không do sinh viên tạo;
- phát hiện các tình huống không có trong synthetic data;
- kiểm tra CRS, tên trường, encoding, geometry và metadata không đồng nhất;
- đánh giá tính tổng quát của phần mềm.

### Không bắt buộc

Dữ liệu thật của một doanh nghiệp khai thác mỏ cụ thể **không phải điều kiện tiên quyết để hoàn thành đề tài**.

---

# 6. Những công việc nào mô phỏng được?

| Công việc | Mô phỏng được? | Ghi chú |
|---|---:|---|
| Thiết kế mô hình metadata | Có | Không cần dữ liệu thật |
| Đọc Shapefile/GeoJSON/GeoPackage | Có | Synthetic data đủ |
| Đọc GeoTIFF | Có | Có thể tự sinh raster |
| Trích CRS | Có | Tự tạo nhiều CRS khác nhau |
| Trích bounding box | Có | Ground truth biết trước |
| Trích schema thuộc tính | Có | Tự định nghĩa |
| Kiểm tra NULL | Có | Chủ động tạo |
| Kiểm tra duplicate ID | Có | Chủ động tạo |
| Kiểm tra geometry invalid | Có | Chủ động tạo polygon lỗi |
| Kiểm tra missing CRS | Có | Chủ động xóa CRS |
| Kiểm tra geometry empty | Có | Chủ động tạo |
| Kiểm tra NoData raster | Có | Tự tạo raster |
| Unit test | Có | Nên dùng synthetic data |
| Regression test | Có | Nên dùng synthetic data |
| Kiểm thử batch | Có | Tạo hàng trăm file giả lập |
| Kiểm thử hiệu năng sơ bộ | Có | Có thể sinh dataset lớn |
| Kiểm thử encoding/file naming | Có một phần | Nên kết hợp dữ liệu ngoài |
| Kiểm thử dữ liệu không đồng nhất | Có một phần | Dữ liệu giống thật phù hợp hơn |
| Đánh giá khả năng tổng quát | Không hoàn toàn | Cần dữ liệu ngoài/sẵn có |
| Xác nhận tính hữu dụng thực tế | Không hoàn toàn | Nên có chuyên gia hoặc dataset thực/giống thật |

---

# 7. Các trường hợp lỗi cần chủ động mô phỏng

Sinh viên nên xây dựng một bộ dữ liệu kiểm thử có lỗi, ví dụ:

```text
TestCases/
├── missing_crs.gpkg
├── invalid_polygon.gpkg
├── empty_geometry.gpkg
├── duplicate_id.gpkg
├── null_attributes.gpkg
├── mixed_geometry.gpkg
├── raster_no_crs.tif
├── raster_nodata.tif
└── unusual_field_names.gpkg
```

Các lỗi cần kiểm tra tối thiểu:

- không có CRS;
- geometry không hợp lệ;
- geometry rỗng;
- thuộc tính NULL;
- ID trùng;
- raster không có georeference;
- raster không có CRS;
- raster có NoData;
- tên trường không đồng nhất;
- định dạng không được hỗ trợ.

---

# 8. Kế hoạch thực hiện 14 tuần

## Tuần 1 – Khảo sát bài toán và khóa phạm vi

### Công việc

- khảo sát dữ liệu GIS trong mỏ lộ thiên;
- xác định các nhóm dữ liệu cần hỗ trợ;
- khảo sát QGIS, GDAL/OGR;
- xác định format bắt buộc;
- khóa phạm vi đề tài.

### Dữ liệu

- chưa cần dữ liệu thực;
- sử dụng các ví dụ GIS đơn giản.

### Kết quả

- đặc tả bài toán;
- phạm vi đề tài;
- danh sách format;
- danh sách metadata cần trích.

### Tiêu chí hoàn thành

Có tài liệu yêu cầu rõ ràng và không còn phụ thuộc vào bài toán mỏ hầm lò.

---

## Tuần 2 – Thiết kế mô hình metadata thống nhất

### Công việc

- thiết kế cấu trúc metadata chung;
- xác định metadata vector;
- xác định metadata raster;
- thiết kế JSON schema;
- xác định các chỉ tiêu kiểm tra chất lượng.

### Dữ liệu

**Mô phỏng hoàn toàn.**

### Kết quả

Ví dụ:

```json
{
  "identification": {},
  "spatial_reference": {},
  "extent": {},
  "schema": {},
  "statistics": {},
  "quality": {}
}
```

### Tiêu chí hoàn thành

Có metadata schema ổn định để các module sau cùng sử dụng.

---

## Tuần 3 – Xây dựng bộ dữ liệu mô phỏng cơ sở

### Công việc

Tạo các lớp:

- mine boundary;
- pit boundary;
- bench;
- haul road;
- blast hole;
- survey point;
- stockpile;
- DEM.

### Dữ liệu

**100% mô phỏng.**

### Kết quả

Một bộ `Synthetic_OpenPit_v1`.

### Tiêu chí hoàn thành

Có ít nhất:

- 5 lớp vector;
- 1 raster;
- ít nhất 2 loại geometry;
- dữ liệu có CRS xác định.

---

## Tuần 4 – Phát triển module đọc vector

### Công việc

Đọc:

- Shapefile;
- GeoJSON;
- GeoPackage.

Trích:

- geometry;
- CRS;
- feature count;
- bounding box;
- schema;
- kiểu dữ liệu trường.

### Dữ liệu

**Synthetic data.**

### Kết quả

`VectorMetadataExtractor`.

### Tiêu chí hoàn thành

Metadata sinh ra phải khớp với ground truth của bộ dữ liệu mô phỏng.

---

## Tuần 5 – Phát triển module đọc raster

### Công việc

Đọc GeoTIFF và trích:

- width/height;
- band;
- datatype;
- CRS;
- resolution;
- extent;
- NoData;
- min/max.

### Dữ liệu

**Synthetic GeoTIFF + DEM thật công khai nếu có.**

### Kết quả

`RasterMetadataExtractor`.

### Tiêu chí hoàn thành

Đọc được ít nhất DEM và một raster thông thường.

---

## Tuần 6 – Chuẩn hóa metadata

### Công việc

- hợp nhất output vector/raster;
- chuẩn hóa field name;
- chuẩn hóa CRS representation;
- xây dựng JSON output;
- xây dựng module batch processing.

### Dữ liệu

**Mô phỏng.**

### Kết quả

```text
Input Dataset
      |
      v
Raw Metadata
      |
      v
Normalized Metadata
      |
      v
JSON
```

### Tiêu chí hoàn thành

Tất cả các format dùng chung một cấu trúc metadata đầu ra.

---

## Tuần 7 – Phát triển kiểm tra chất lượng vector

### Công việc

Phát hiện:

- missing CRS;
- empty geometry;
- invalid geometry;
- NULL attribute;
- duplicate ID;
- geometry type không mong muốn.

### Dữ liệu

**Dữ liệu lỗi mô phỏng.**

### Kết quả

`VectorQualityChecker`.

### Tiêu chí hoàn thành

Có bộ test xác định rõ trường hợp PASS/FAIL.

---

## Tuần 8 – Phát triển kiểm tra chất lượng raster

### Công việc

Phát hiện:

- thiếu CRS;
- thiếu georeference;
- NoData;
- raster rỗng/bất thường;
- resolution bất thường;
- metadata không đầy đủ.

### Dữ liệu

**Synthetic raster có lỗi.**

Có thể bổ sung raster công khai.

### Kết quả

`RasterQualityChecker`.

### Tiêu chí hoàn thành

Có ít nhất 3–5 loại kiểm tra raster.

---

## Tuần 9 – Xây dựng bộ dữ liệu mỏ lộ thiên giống thật

### Công việc

Xây dựng `OpenPit_Realistic_v1`:

- địa hình thực hoặc gần thực;
- moong;
- bench;
- đường vận tải;
- bãi thải;
- stockpile;
- blast hole;
- survey point.

Bổ sung thuộc tính gần với nghiệp vụ mỏ.

### Dữ liệu

**Dữ liệu giống thật/bán mô phỏng.**

Đây là tuần quan trọng vì dataset này sẽ dùng cho đánh giá tích hợp.

### Kết quả

Bộ dataset dùng như bộ kiểm thử chính.

### Tiêu chí hoàn thành

Dataset đủ phức tạp để không còn mang tính "demo GIS đơn giản".

---

## Tuần 10 – Kiểm thử với dữ liệu ngoài hệ thống

### Công việc

- thu thập một số dataset GIS công khai;
- chạy công cụ trên dữ liệu không do sinh viên tạo;
- ghi nhận các lỗi;
- xử lý encoding, field name, CRS, cấu trúc layer khác biệt.

### Dữ liệu

**Cần dữ liệu thật hoặc dữ liệu GIS công khai.**

Không bắt buộc dữ liệu phải là dữ liệu mỏ.

### Kết quả

Bảng compatibility:

| Dataset | Format | Result | Problem |
|---|---|---|---|

### Tiêu chí hoàn thành

Chứng minh phần mềm không chỉ hoạt động với synthetic data của sinh viên.

---

## Tuần 11 – Xây dựng giao diện và báo cáo

### Công việc

Xây dựng giao diện tối thiểu:

- chọn thư mục;
- quét dataset;
- hiển thị danh sách file;
- hiển thị metadata;
- hiển thị warning/error;
- xuất JSON;
- xuất báo cáo HTML.

### Dữ liệu

Dùng cả:

- synthetic;
- realistic;
- public data.

### Kết quả

Prototype hoàn chỉnh.

### Tiêu chí hoàn thành

Người dùng có thể sử dụng phần mềm mà không cần chạy lệnh GDAL thủ công.

---

## Tuần 12 – Kiểm thử tích hợp và hiệu năng

### Công việc

- batch processing;
- nhiều file;
- file dung lượng lớn;
- đo thời gian;
- đo mức sử dụng bộ nhớ;
- kiểm thử lỗi input.

### Dữ liệu

Chủ yếu:

**mô phỏng + dữ liệu giống thật.**

Có thể tự sinh:

- 100;
- 500;
- 1.000 file GIS

để kiểm thử batch.

### Kết quả

Bảng benchmark.

Ví dụ:

| Test | Files | Size | Time |
|---|---:|---:|---:|

### Tiêu chí hoàn thành

Có số liệu đánh giá định lượng.

---

## Tuần 13 – Đánh giá kết quả và hoàn thiện

### Công việc

Đánh giá:

- độ chính xác metadata;
- tỷ lệ phát hiện lỗi;
- format hỗ trợ;
- khả năng batch;
- hiệu năng;
- hạn chế.

So sánh output với:

- QGIS;
- `gdalinfo`;
- `ogrinfo`.

### Dữ liệu

Phải dùng đủ:

1. synthetic;
2. realistic;
3. public/real-world GIS data.

### Kết quả

Bảng đánh giá cuối cùng.

### Tiêu chí hoàn thành

Có bằng chứng định lượng cho tính đúng đắn của công cụ.

---

## Tuần 14 – Hoàn thiện luận văn và demo

### Công việc

- hoàn thiện source code;
- đóng gói phần mềm;
- hoàn thiện hướng dẫn sử dụng;
- hoàn thiện luận văn;
- chuẩn bị slide;
- chuẩn bị demo;
- chuẩn bị dataset demo cố định.

### Dữ liệu

Chọn 2 bộ:

1. synthetic có ground truth;
2. realistic/public dataset.

### Kết quả

- source code;
- executable/package;
- tài liệu;
- luận văn;
- slide;
- demo.

---

# 9. Tổng hợp mức độ sử dụng dữ liệu theo từng giai đoạn

| Tuần | Mô phỏng | Giống thật | Dữ liệu thực/công khai |
|---:|:---:|:---:|:---:|
| 1 | ✓ | | |
| 2 | ✓ | | |
| 3 | ✓ | | |
| 4 | ✓ | | |
| 5 | ✓ | | Có thể |
| 6 | ✓ | | |
| 7 | ✓ | | |
| 8 | ✓ | | Có thể |
| 9 | | ✓ | Có thể dùng DEM thật |
| 10 | | ✓ | **Bắt buộc nên có** |
| 11 | ✓ | ✓ | ✓ |
| 12 | ✓ | ✓ | Có thể |
| 13 | ✓ | ✓ | **Nên có** |
| 14 | ✓ | ✓ | Có thể |

Như vậy, khoảng **70–80% công việc kỹ thuật có thể thực hiện bằng dữ liệu mô phỏng hoặc bán mô phỏng**.

Dữ liệu thật chủ yếu cần để:

- kiểm tra tính tổng quát;
- phát hiện các tình huống ngoài dự kiến;
- tăng độ tin cậy cho phần đánh giá cuối cùng.

---

# 10. Sản phẩm đầu ra dự kiến

## Phần mềm

- source code;
- công cụ CLI hoặc desktop/web UI đơn giản;
- module vector metadata;
- module raster metadata;
- module quality checking;
- module normalization;
- module report.

## Dữ liệu

- `Synthetic_OpenPit`;
- `Synthetic_OpenPit_ErrorCases`;
- `OpenPit_Realistic`;
- một tập dữ liệu GIS công khai dùng cho validation.

## Tài liệu

- đặc tả metadata;
- đặc tả testcase;
- hướng dẫn sử dụng;
- báo cáo đánh giá;
- luận văn.

---

# 11. Tiêu chí nghiệm thu đề xuất

## Mức bắt buộc

Công cụ phải:

1. đọc được Shapefile;
2. đọc được GeoJSON;
3. đọc được GeoPackage;
4. đọc được GeoTIFF;
5. trích được CRS;
6. trích được extent;
7. trích được schema;
8. trích được feature count;
9. phát hiện được một số lỗi geometry;
10. phát hiện missing CRS;
11. xử lý batch;
12. xuất metadata JSON.

## Mức khá

Bổ sung:

- thống kê thuộc tính;
- raster quality checking;
- báo cáo HTML;
- giao diện;
- benchmark.

## Mức tốt

Bổ sung:

- cấu hình metadata profile;
- hệ thống plugin/adapter;
- REST API;
- khả năng tích hợp QGIS;
- PostGIS;
- tự động sinh báo cáo kiểm tra dữ liệu.

---

# 12. Các rủi ro chính

| Risk | Mức | Cách kiểm soát |
|---|---:|---|
| Không có dữ liệu mỏ thực | Trung bình | Synthetic + realistic + public GIS |
| Scope quá rộng | Cao | Chỉ vector/raster 2D/2.5D |
| Thêm LiDAR quá sớm | Cao | Để mở rộng |
| Thêm mỏ hầm lò | Cao | Để hướng phát triển |
| Format proprietary | Cao | Không hỗ trợ trong phiên bản cử nhân |
| Sinh viên chỉ gọi `gdalinfo` | Cao | Bắt buộc normalization + QA + batch |
| Metadata semantic khó suy luận | Cao | Không yêu cầu AI tự đoán |
| CRS sai/thiếu | Trung bình | Detect + warning, không tự suy đoán |
| Dataset lớn | Trung bình | Benchmark và giới hạn kích thước |
| GUI chiếm quá nhiều thời gian | Trung bình | Chỉ làm giao diện tối thiểu |

---

# 13. Phạm vi cần khóa

## Trong phạm vi

- mỏ lộ thiên;
- vector;
- raster;
- metadata;
- data profiling;
- kiểm tra chất lượng cơ bản;
- batch processing;
- JSON/report.

## Ngoài phạm vi

- mỏ hầm lò;
- geological solid model;
- full 3D GIS;
- BIM;
- CAD mining model;
- LiDAR bắt buộc;
- dữ liệu streaming;
- AI/ML bắt buộc;
- proprietary mining formats;
- tối ưu production-scale enterprise.

---

# 14. Hướng phát triển sau đề tài

Sau khi hoàn thành phiên bản cho mỏ lộ thiên, kiến trúc có thể mở rộng sang:

- dữ liệu mỏ hầm lò;
- LineStringZ và network đường lò;
- shaft;
- level;
- roadway;
- crosscut;
- stope;
- borehole;
- point cloud LAS/LAZ;
- geological model;
- PostGIS;
- GeoServer;
- STAC;
- QGIS plugin.

Việc tách mỏ hầm lò thành giai đoạn sau giúp đề tài cử nhân hiện tại có phạm vi đủ rõ, khả thi trong 14 tuần và vẫn có hướng nghiên cứu/phát triển tiếp theo.

---

# 15. Phát biểu ngắn gọn dùng trong đề cương

> Đề tài nghiên cứu và xây dựng công cụ phần mềm có khả năng tự động quét, trích rút, chuẩn hóa metadata và đánh giá sơ bộ chất lượng các bộ dữ liệu GIS phục vụ mỏ lộ thiên. Công cụ tập trung vào các định dạng GIS phổ biến gồm Shapefile, GeoJSON, GeoPackage và GeoTIFF; tự động xác định các thông tin như kiểu dữ liệu, cấu trúc thuộc tính, hệ tọa độ, phạm vi không gian, số lượng đối tượng, thông tin raster và một số lỗi chất lượng dữ liệu. Hệ thống được kiểm thử trên ba nhóm dữ liệu gồm dữ liệu mô phỏng có ground truth, dữ liệu mỏ lộ thiên bán mô phỏng có cấu trúc gần thực tế và một số bộ dữ liệu GIS công khai. Kết quả của đề tài là một prototype có khả năng xử lý theo lô, xuất metadata chuẩn hóa và hỗ trợ người dùng đánh giá nhanh tình trạng của bộ dữ liệu GIS trước khi đưa vào các quy trình xử lý tiếp theo.
