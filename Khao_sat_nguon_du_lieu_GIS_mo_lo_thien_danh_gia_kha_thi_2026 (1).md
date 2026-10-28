# KHẢO SÁT NGUỒN DỮ LIỆU GIS CÔNG KHAI VÀ ĐÁNH GIÁ TÍNH KHẢ THI ĐỀ TÀI

**Đề tài:** Xây dựng công cụ tự động trích rút, chuẩn hóa metadata và đánh giá sơ bộ chất lượng dữ liệu GIS phục vụ mỏ lộ thiên  
**Đối tượng:** Sinh viên thực hiện đồ án tốt nghiệp cử nhân; thời gian 14 tuần  
**Ngày khảo sát:** 08/10/2026  
**Tình trạng:** Tài liệu hướng dẫn khảo sát và lựa chọn dữ liệu. Các trang nguồn và khả năng cung cấp định dạng đã được kiểm tra công khai; **chưa tải và mở toàn bộ các bộ dữ liệu**. Trạng thái từng liên kết tải cần được kiểm tra lại khi triển khai.

---

## 1. Kết luận điều hành

**Đề tài khả thi trong 14 tuần, nếu chỉ yêu cầu dữ liệu GIS vector/raster 2D–2.5D và không bắt buộc có dữ liệu sản xuất của mỏ đang hoạt động.** Các nguồn công khai đủ để xây dựng các bài kiểm thử độc lập: (i) ranh giới moong mỏ và diện tích khai khoáng thực; (ii) polygon pháp lý liên quan khai khoáng; (iii) địa hình DEM, ảnh vệ tinh; (iv) dữ liệu đường và đối tượng địa lý; (v) Shapefile, GeoPackage và GeoTIFF. GeoJSON có thể lấy từ một số dịch vụ truy vấn hoặc tạo bản chuyển đổi có nguồn gốc rõ ràng.

**Giới hạn quan trọng:** Dữ liệu công khai thường **không cung cấp đầy đủ** bench/tầng khai thác, tuyến vận tải bên trong mỏ, vị trí lỗ khoan nổ mìn, mô hình thiết kế và thuộc tính vận hành. Các lớp này cần dữ liệu tổng hợp/bán mô phỏng, phải dán nhãn `SYNTHETIC` hoặc `DERIVED`. Không được mô tả lớp giả lập là dữ liệu thực từ doanh nghiệp.

**Bộ dữ liệu tối thiểu nên chốt:**

1. **Queensland Abandoned Mines – Pit**: polygon moong thực, lấy mẫu qua ArcGIS REST, ưu tiên thử trước.
2. **Zenodo – A global-scale geodatabase of mine areas (24.605 polygon)**: thử Shapefile khai khoáng thực, cỡ tệp nén công bố ~21,7 MB.
3. **Copernicus DEM GLO-30/GLO-90** hoặc **USGS 3DEP**: lấy một DEM thật và xuất GeoTIFF.
4. **Geofabrik OpenStreetMap**: trích xuất các lớp đường/địa vật thực (ưu tiên vùng nhỏ, không cần tải toàn bộ Việt Nam nếu chỉ thử một khu vực).
5. **Synthetic_OpenPit**: sinh bench, haul road, blast hole, stockpile và bộ ca lỗi có nhãn ground truth.

Kết luận khả thi là **đánh giá chuyên môn có điều kiện**, không phải xác nhận từ thử nghiệm phần mềm đã được xây dựng. Mốc nghiệm thu cuối cùng phải dựa trên các phép đo ở mục 10.

## 2. Bài toán gốc và phạm vi cần giữ

Theo kế hoạch 14 tuần đã thống nhất, phần mềm cần: quét thư mục/tập dữ liệu; nhận dạng Shapefile, GeoPackage, GeoJSON, GeoTIFF; trích metadata vector/raster; chuẩn hóa một JSON schema; kiểm tra các lỗi cơ bản như thiếu CRS, geometry invalid/empty, NULL, duplicate ID, NoData hoặc thiếu georeference; xử lý theo lô; xuất JSON và báo cáo HTML/UI tối giản. QGIS, `ogrinfo`, `gdalinfo` được dùng làm công cụ so sánh độc lập.

**Không bắt buộc:** mỏ hầm lò, mô hình địa chất 3D, LAS/LAZ, CAD/BIM, định dạng mỏ thương mại, suy luận AI về ngữ nghĩa, máy chủ GIS sản xuất, tính toán thiết kế khai thác. Không làm nhận dạng đối tượng từ ảnh vệ tinh: ảnh chỉ là một nguồn dữ liệu đầu vào để kiểm tra metadata, không phải đầu bài thị giác máy tính.

### 2.1. Ba khái niệm dễ nhầm

- **Metadata kỹ thuật**: định dạng, file/layer, CRS, extent, trường thuộc tính, feature count, raster bands/size/resolution/NoData, thống kê.
- **Metadata nghiệp vụ**: tên mỏ, loại lớp `bench`, `haul_road`, chủ sở hữu, kỳ đo đạc, thời điểm cập nhật, ý nghĩa trường. Những thông tin này **không thể suy đoán đáng tin cậy chỉ từ hình học**; phải đọc metadata/tên lớp hoặc nhận cấu hình do người dùng cung cấp.
- **Chất lượng dữ liệu**: phép kiểm tra theo luật. `NoData` tồn tại không mặc nhiên là lỗi; dữ liệu thiếu CRS là cảnh báo chứ không đủ để khẳng định tọa độ sai; `NULL` không lỗi nếu trường không bắt buộc; duplicate ID cần xác định rõ cột khóa nghiệp vụ.

---

## 3. Danh mục nguồn GIS trên Internet — xếp ưu tiên

Quy ước: **A = ưu tiên cao, dùng sớm**; **B = hỗ trợ quan trọng**; **C = mở rộng hoặc chỉ dùng nếu đủ tài nguyên**. "Đã xác minh" = thông tin trang nguồn/REST công khai, **không đồng nghĩa đã thử tải thành công và phân tích đầy đủ**.

| ID | Nguồn/đơn vị | Nội dung, kiểu dữ liệu | Quy mô / truy cập | Mức | Hạn chế chính |
|---|---|---|---|---|---|
| D01 | Queensland Government — Abandoned Mines, `Pit` | **Polygon moong khai thác lộ thiên**, có trường thuộc tính, REST trả GeoJSON | Dịch vụ ArcGIS công khai; tối đa 2.000 đối tượng/truy vấn theo cấu hình lớp | **A** | Moong ở mỏ bỏ hoang; không phải dữ liệu bench chi tiết; phải phân trang |
| D02 | Tang và cộng sự — *A global-scale geodatabase of mine areas* (Zenodo) | 24.605 polygon liên quan open-cut pit, bãi thải, hồ quặng đuôi, cơ sở chế biến | File `Shape file.rar` 21,7 MB (quy mô nén công bố) | **A** | Có thể là tập hỗn hợp đối tượng khai khoáng; cần xem schema và phân loại thật |
| D03 | Tang & Werner — *Global mining footprint* (Zenodo) | 74.548 polygon hình học khai khoáng; Shapefile | Tổng tập tệp ~320,2 MB; `.shp` ~296,2 MB | **B** | Lớn; cần tải đủ thành phần SHP/SHX/DBF/PRJ; không phải chi tiết vận hành |
| D04 | Cheng và cộng sự — global mining land use/cover (Zenodo) | GPKG phân lớp sử dụng đất vùng khai khoáng, `fid`, `index_n`, `class_name`, `area_m2`, `year` | 9 ZIP; tổng công bố 32,2 GB; Đông Nam Á ~1,3 GB; GPKG tối đa 5.000 features/tệp | **C** | Dung lượng lớn, không phù hợp nguồn bắt buộc cho sinh viên; chỉ lấy mẫu nhỏ nếu có điều kiện |
| D05 | Queensland Government — Mining lease | **Polygon khu vực cấp phép khai thác**; REST hỗ trợ GeoJSON | FeatureServer lớp 120 | **B** | **Ranh giới giấy phép ≠ ranh giới moong thực tế** |
| D06 | Copernicus DEM GLO-30 / GLO-90 | DEM độ cao phủ toàn cầu 30 m / 90 m; dữ liệu raster | Tải qua Copernicus Browser/API, có điều kiện đăng ký/điều khoản | **A/B** | 30 m không đủ để biểu diễn bench thực tế; kiểm tra chính sách truy cập từng dịch vụ |
| D07 | USGS The National Map / 3DEP | DEM (một số vùng có độ phân giải cao hơn), địa hình, đường, sông, ranh giới | Web downloader/API; phạm vi Hoa Kỳ | **B** | Chỉ phù hợp địa bàn Hoa Kỳ |
| D08 | Geofabrik / OpenStreetMap | Shapefile/GPKG mạng đường, thủy hệ, địa vật | Có bộ Việt Nam `.shp.zip`, `.gpkg.zip`, `.osm.pbf` | **B** | Không đồng nghĩa có đường vận tải trong mỏ; kiểm tra ODbL khi chia sẻ |
| D09 | USGS Landsat Collection 2 | Ảnh vệ tinh/multiband, có thể dùng raster bands | EarthExplorer; dữ liệu Landsat miễn phí | **B** | Chọn cảnh/ban nhạc phù hợp, chuyển/giải nén; ảnh không phải orthophoto UAV |
| D10 | Natural Earth | Ranh giới, đường, địa hình khái quát; SHP/GPKG | Vector nhiều tỷ lệ bản đồ | **B** | Tỷ lệ bản đồ quá thô đối với chi tiết moong; tốt cho kiểm thử format/schema |
| D11 | Global Energy Monitor — Global Coal Mine Tracker | Danh mục và vị trí tài sản mỏ than, thuộc tính mỏ | Bảng dữ liệu/bản đồ công khai; bản cập nhật 08/2026 | **B/C** | Điểm/vị trí và record quản lý không thay thế polygon bench hoặc pit |

### 3.1. D01 — Queensland Abandoned Mines, lớp Pit: đề nghị bắt đầu tại đây

**Trang lớp chính thức:** https://spatial-gis.information.qld.gov.au/arcgis/rest/services/GeoscientificInformation/AbandonedMines/MapServer/85

Đây là trường hợp đặc biệt gần bài toán: cơ quan quản lý của bang Queensland (Australia) công bố một Feature Layer loại **`esriGeometryPolygon`**, mô tả các moong mỏ bề mặt ở địa điểm khai khoáng đã bỏ hoang, gồm open cut có/không có tầng khai thác, strip mining, alluvial mining. Theo bản mô tả REST, lớp hỗ trợ `JSON`, `geoJSON`, `PBF`, phép `Query`, phân trang và số lượng tối đa 2.000 record/truy vấn. Dịch vụ cho biết CRS của extent là Web Mercator **EPSG:3857**; tuy nhiên khi xuất GeoJSON, sinh viên **phải kiểm tra CRS đầu ra**, không mặc nhiên gán EPSG:3857.

Các trường được công bố trong schema gồm: `objectid`, `ftr_sub`, `program_site_id`, `ams_id`, `pr_method`, `ftr_rehab`, `rehab_yr`, `minocc_id`, `shape`. Có thể dùng trực tiếp để thử `field list`, `field type`, `feature count`, `NULL`, `extent`, `geometry validation`, trích thuộc tính theo lớp.

**Hướng dẫn thử:**

1. Mở trang lớp; ở cuối trang chọn **Query**.
2. Nhập `where=1=1`, `outFields=*`, `returnGeometry=true`, `resultRecordCount=100`, `resultOffset=0`, `f=geojson` (nếu giao diện hỗ trợ).
3. Ghi dữ liệu trả về ra `qld_pit_sample.geojson`; mở trong QGIS, kiểm tra feature count, extent, CRS.
4. Nếu API trả lỗi hoặc GeoJSON không đúng dạng mong muốn, dùng giao diện REST Query và tham số được liệt kê tại đó; xem `f=json` để kiểm tra lỗi máy chủ. Giảm `resultRecordCount` nếu cần.
5. Tăng `resultOffset` tuần tự, kiểm tra `objectid` và loại bỏ đối tượng trùng ở ranh giới trang. Tuyệt đối không cho rằng một trang 2.000 kết quả đã là toàn bộ lớp.

**Ví dụ truy vấn mẫu (cần thử lại khi sử dụng):**

```text
https://spatial-gis.information.qld.gov.au/arcgis/rest/services/GeoscientificInformation/AbandonedMines/MapServer/85/query?where=1%3D1&outFields=*&returnGeometry=true&resultRecordCount=100&resultOffset=0&f=geojson
```

**Giá trị nghiên cứu:** đối chứng metadata trên polygon mỏ lộ thiên thật, tránh việc chỉ chạy công cụ trên polygon do mình tự vẽ. **Không nên:** dùng lớp này để kết luận chất lượng địa hình kỹ thuật hoặc điều kiện khai thác thực tế.

### 3.2. D02 — A global-scale geodatabase of mine areas (Zenodo)

- **Nguồn:** https://zenodo.org/records/5091250
- **Nội dung công bố:** tổng cộng **24.605 polygon** vùng liên quan khai khoáng, gồm open-cut pits, khu nghiền/chế biến, bãi đất đá thải và tailings.
- **Cách lấy:** trên trang Zenodo tải `Shape file.rar` (~21,7 MB), giải nén; xác minh có `.shp`, `.shx`, `.dbf`, `.prj` và các thành phần khác hay không; mở bằng QGIS.
- **Kiểm thử phù hợp:** nhận dạng SHP, kiểm tra file phụ, schema, feature count, geometry validity, phân bố NULL, CRS, so sánh với `ogrinfo`.
- **Cảnh báo:** con số 24.605 là toàn bộ polygon nghiên cứu, không có nghĩa là 24.605 moong mỏ. Cần tra trường phân loại sau khi mở dữ liệu; không tự suy diễn tên lớp.
- **Quyền sử dụng:** cần đọc phần giấy phép/rights ngay trên phiên bản Zenodo trước khi đóng gói lại dữ liệu để nộp hoặc chia sẻ.

### 3.3. D03 — Global mining footprint mapped from high-resolution satellite imagery (Zenodo)

- **Nguồn:** https://zenodo.org/records/7894216
- **DOI:** https://doi.org/10.5281/zenodo.7894216
- **Mô tả:** **74.548 polygon**, bao phủ khoảng **66.000 km²** đối tượng liên quan khai khoáng trên thế giới (hố khai thác, bãi thải, hồ, tailings, cơ sở khai thác và xử lý).
- **Tệp:** tập Shapefile được công bố theo các tệp riêng (`.shp` ~296,2 MB, `.dbf` ~22,6 MB, `.shx`, `.prj`, `.cpg`, `.xml`,...). Tổng khoảng 320,2 MB.
- **Ứng dụng:** kiểm tra thời gian mở SHP lớn, schema, bounding box, số lượng đối tượng và batch/report. Có thể cắt một vùng nhỏ bằng QGIS thành sample có provenance.
- **Chú ý:** chỉ tải `.shp` là chưa đủ. Thiếu `.dbf` không có bảng thuộc tính, thiếu `.shx` có thể không đọc được hoặc phải tái tạo, thiếu `.prj` làm mất thông tin CRS. Các ca thiếu thành phần phải là **bản sao kiểm thử có lỗi**, không phá hỏng bộ gốc.

### 3.4. D04 — Global mining land-use / land-cover dataset (Zenodo, 2025)

- **Nguồn:** https://zenodo.org/records/15726306
- **DOI:** https://doi.org/10.5281/zenodo.15726306
- **Bài nghiên cứu:** https://www.nature.com/articles/s41597-026-06681-x
- **Nội dung:** phân loại sử dụng/che phủ đất tại hơn 80.000 khu vực khai khoáng; 9 file ZIP theo vùng, bên trong là nhiều `.gpkg`, mỗi `.gpkg` tối đa 5.000 features, có `fid`, `index_n`, `class_name`, `area_m2`, `year`.
- **Dung lượng công bố:** tổng **32,2 GB**; gói **South_Eastern_Asia.zip ~1,3 GB**; khác biệt rất lớn so với D02.
- **Ưu điểm:** dữ liệu GPKG thật, có trường số, phân loại, năm, diện tích; tốt cho batch đa file và tính tổng quát.
- **Nhược điểm:** tải và lưu trữ rất nặng; không nên bắt sinh viên tải toàn bộ. Có thể chỉ dùng khi người hướng dẫn đã cấp một mẫu nhỏ hợp lệ.
- **Giấy phép:** bản ghi catalog liên quan ghi **CC BY-SA 4.0**, sinh viên vẫn phải đối chiếu trang Zenodo trước khi phân phối dữ liệu dẫn xuất.
- **Lưu ý khoa học:** `year` phản ánh năm tham chiếu theo nguồn nghiên cứu, **không được suy diễn là năm khởi công/khai thác của từng mỏ**.

### 3.5. D05 — Queensland Mining Lease: ranh giới pháp lý

- **Nguồn REST:** https://spatial-gis.information.qld.gov.au/arcgis/rest/services/Economy/CurrentQldResourceAuthorities/FeatureServer/120
- **Mô tả:** lớp polygon ranh giới quyền/giấy phép khai thác của Queensland; hỗ trợ truy vấn GeoJSON, có phân trang.
- **Kiểm thử:** so sánh hai nguồn có ngữ nghĩa khác nhau: `pit_boundary` vs `mining_lease_boundary`.
- **Nguyên tắc:** ranh giới lease **không được đổi tên thành moong thực tế**. Nếu sử dụng làm `mine_boundary` cho ví dụ, đánh dấu `semantic_mapping=approximate` và giải thích chỉ là ranh giới giấy phép.
- **Portal tổng quát:** https://www.data.qld.gov.au/dataset/queensland-mining-and-exploration-tenure-series . Một số trang resource của portal thực chất chuyển hướng vào catalogue HTML chứ không phải tệp SHP trực tiếp; **REST layer là đường vào có tính thao tác tốt hơn**.

### 3.6. D06 — Copernicus DEM

- **Trang mô tả:** https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- **Độ phủ:** GLO-30 khoảng 30 m; GLO-90 khoảng 90 m; phủ toàn cầu.
- **Truy cập:** tài khoản Copernicus Data Space, Browser/API, chính sách của dữ liệu và dịch vụ cụ thể. Cập nhật **28/07/2026**, dịch vụ **xem GLO-30** có giới hạn đối tượng người dùng phải đăng ký CCM. Không được nhầm hạn chế của view service với khẳng định chung mọi kênh tải GLO-30 bị đóng.
- **Hướng dẫn:** tìm AOI nhỏ (ví dụ vùng mỏ hoặc địa hình đồi núi), chọn DEM phù hợp, tải tile/cắt AOI, chuyển sang `.tif` nếu cần. Giữ nguyên tệp nguồn và ghi công cụ/chuyển đổi đã dùng.
- **Kiểm thử:** width, height, band count, datatype, CRS, bounds, pixel resolution, NoData, statistics, raster transform/georeference.
- **Giới hạn:** 30/90 m không đủ mô tả hình học bench có kích thước nhỏ. Đây là nguồn **độ cao thực để kiểm tra metadata**, không phải DEM đo đạc kỹ thuật mỏ.
- **Điều khoản:** giấy phép sử dụng miễn phí có yêu cầu thông báo nguồn/ghi công thích hợp; đọc điều khoản chi tiết tại nguồn.

### 3.7. D07 — USGS The National Map / 3DEP

- **Nguồn:** https://www.usgs.gov/the-national-map-data-delivery/gis-data-download
- **Ứng dụng:** DEM độ phân giải khác nhau tại Hoa Kỳ, địa hình, ranh giới, giao thông; có Downloader, API, LidarExplorer.
- **Ưu điểm:** nguồn chính phủ minh bạch, nhiều lựa chọn DEM thực. Khi khó truy cập Copernicus, chọn khu vực khai khoáng của Hoa Kỳ và lấy DEM bằng The National Map.
- **Hạn chế:** nguồn này phục vụ lãnh thổ Hoa Kỳ; không dùng làm nguồn DEM Việt Nam.

### 3.8. D08 — OSM/Geofabrik Việt Nam

- **Trang Việt Nam:** https://download.geofabrik.de/asia/vietnam.html
- **Trang giới thiệu/tải:** https://www.geofabrik.de/data/download.html
- **Định dạng:** `.osm.pbf`, `.shp.zip` và `.gpkg.zip` theo bộ dữ liệu công bố.
- **Ứng dụng:** lớp đường, thủy hệ, công trình địa lý để kiểm thử schema/CRS/encoding và đối tượng không do sinh viên tạo. Nên chọn AOI nhỏ qua QGIS/Overpass hoặc cắt sau khi tải toàn quốc.
- **Bối cảnh:** tệp toàn Việt Nam có dung lượng hàng trăm MB và cập nhật thường xuyên; không cần đồng loạt tải toàn bộ cho đồ án.
- **Giấy phép:** dữ liệu OSM theo **ODbL 1.0**; phải ghi nguồn và xem nghĩa vụ với cơ sở dữ liệu dẫn xuất khi chia sẻ.
- **Lưu ý:** đường OSM quanh khu mỏ ≠ đường vận tải nội bộ mỏ (haul road) có độ dốc/chiều rộng/tải trọng đáng tin cậy.

### 3.9. D09 — USGS Landsat (đầu vào raster khác DEM)

- **Nguồn:** https://www.usgs.gov/landsat-missions/landsat-data-access
- **Cổng:** https://earthexplorer.usgs.gov/
- **Đặc tính:** ảnh vệ tinh nhiều band, chính sách dữ liệu miễn phí, có thể tải từng band của Collection 2.
- **Ứng dụng:** kiểm thử raster đa band, datatype, georeference, thống kê; bổ sung một raster không phải DEM.
- **Lưu ý:** Landsat không đương nhiên là orthophoto độ phân giải cao của mỏ. Không cần xây dựng thuật toán giải đoán ảnh trong đề tài.

### 3.10. D10 — Natural Earth

- **Nguồn:** https://www.naturalearthdata.com/downloads/
- **Định dạng:** các bộ SHP/SQLite/GPKG và raster, ba mức tỷ lệ bản đồ 1:10m, 1:50m, 1:110m.
- **Ứng dụng:** bộ so sánh độc lập, dữ liệu vector dễ tái lập và phù hợp cho kiểm thử thuộc tính, phạm vi không gian, đổi định dạng.
- **Giới hạn:** dữ liệu quy mô thế giới có độ chi tiết quá thấp để đóng vai dữ liệu thiết kế mỏ.

### 3.11. D11 — Global Energy Monitor, Global Coal Mine Tracker

- **Nguồn:** https://globalenergymonitor.org/projects/global-coal-mine-tracker
- **Công bố:** bản cập nhật tháng 08/2026 theo trang dự án; dữ liệu thông tin về các mỏ than và thuộc tính quản lý.
- **Ứng dụng:** liên kết thông tin mỏ ở mức danh mục và kiểm thử trường thuộc tính/ngữ nghĩa khi dữ liệu download thích hợp.
- **Giới hạn:** tọa độ hay record mỏ không mặc định cung cấp polygon khu vực khai thác hoặc DEM. Không dùng để chứng minh khả năng đọc bench.

---

## 4. Nguồn nào thực sự đáp ứng lớp dữ liệu mỏ lộ thiên?

| Lớp theo đề tài | Có dữ liệu công khai gần tương đương? | Nguồn đề xuất | Xử lý thực tế |
|---|---|---|---|
| Ranh giới moong (`pit_boundary`) | **Có, tương đối tốt** | D01; D02; D03 | D01 ưu tiên; kiểm tra semantics |
| Ranh giới toàn khu mỏ (`mine_boundary`) | **Có nhưng dễ nhầm** | D05 (lease); một số D02/D03 | Ghi rõ là lease hay physical footprint |
| Tầng khai thác (`bench`) | **Khó tìm bộ vector mở đủ chi tiết** | Không chốt nguồn tin cậy | **Mô phỏng**, có `elevation`, `bench_id` |
| Đường vận tải (`haul_road`) | OSM có đường nhưng không đủ nghiệp vụ | D08 làm đường ngoài mỏ | **Mô phỏng** đường trong mỏ, độ rộng/độ dốc |
| Bãi thải (`waste_dump`) | Có loại đối tượng ở một số kho mining footprint | D02/D03/D04 | Kiểm tra nhãn từng feature; có thể mô phỏng bổ sung |
| Kho chứa (`stockpile`) | Chưa xác minh lớp chuyên biệt công khai | — | Mô phỏng |
| Lỗ khoan nổ mìn (`blast_hole`) | Rất khó có dữ liệu công khai đầy đủ | — | Mô phỏng bắt buộc nếu muốn thử point attributes |
| Điểm khảo sát (`survey_point`) | Điểm tọa độ thực có thể tìm từ nguồn khác | D08 hoặc dữ liệu công khai địa hình | Mô phỏng kèm Z và mã điểm |
| DEM/DTM | **Có** | D06/D07 | Tải hoặc cắt AOI, xuất GeoTIFF |
| Ảnh raster/orthophoto | Ảnh vệ tinh có; orthophoto mỏ UAV chưa chốt | D09 | Dùng Landsat test raster, không gọi là UAV orthophoto |

**Kết luận:** không có bằng chứng một bộ open data miễn phí duy nhất cung cấp đủ 8–10 lớp dữ liệu mỏ với cùng thời điểm, cùng hệ tọa độ và đầy đủ thuộc tính vận hành. Sinh viên cần dựng **dataset tổ hợp có provenance**, thay vì mô tả các lớp từ nhiều nguồn ở xa nhau là bộ GIS hoàn chỉnh của một mỏ thật.

## 5. Đề xuất 03 gói dữ liệu bàn giao nội bộ

```text
GIS_Metadata_Thesis_Data/
├── 00_source_registry/
│   ├── sources.csv
│   ├── LICENSE_NOTES.md
│   └── DOWNLOAD_LOG.md
├── 01_public_real/
│   ├── qld_pit_sample/
│   ├── global_mine_areas_sample/
│   ├── dem_sample/
│   └── osm_road_sample/
├── 02_synthetic_openpit/
│   ├── mine_boundary.gpkg
│   ├── pit_boundary.gpkg
│   ├── benches.gpkg
│   ├── haul_roads.gpkg
│   ├── waste_dumps.gpkg
│   ├── stockpiles.gpkg
│   ├── survey_points.gpkg
│   ├── blast_holes.gpkg
│   └── dem.tif
├── 03_error_cases/
│   ├── missing_crs.gpkg
│   ├── invalid_polygon.gpkg
│   ├── empty_geometry.gpkg
│   ├── null_required_field.gpkg
│   ├── duplicate_business_id.gpkg
│   ├── missing_shapefile_component/
│   ├── raster_missing_crs.tif
│   ├── raster_missing_georeference.tif
│   └── raster_with_nodata.tif
├── 04_expected_results/
│   ├── golden_metadata/
│   └── expected_qa_findings.csv
└── 05_benchmarks/
    ├── small/
    ├── medium/
    └── large/
```

**Gói P1 – Public real:** tài liệu phải ghi từng bộ lấy ở đâu, phiên bản/ngày tải, license, AOI, kiểu gốc, kiểu chuyển đổi, CRS gốc/sau chuyển đổi, số đối tượng, hạn chế. Không sửa dữ liệu gốc; copy mẫu để test.

**Gói P2 – Synthetic:** hình học và thuộc tính mỏ giả lập do sinh viên tạo, kiểm soát được ground truth; riêng DEM có thể dùng raster tổng hợp, hoặc dùng DEM công khai làm nền và mô tả phép biến đổi.

**Gói P3 – Error cases:** mỗi file đúng 1 lỗi chủ đạo (và một số tổ hợp lỗi có chủ đích). Có file mẫu tương ứng không lỗi để so sánh. `raster_with_nodata.tif` chỉ nên bị đánh dấu lỗi nếu NoData vi phạm một luật đã cấu hình.

### 5.1. `sources.csv` — cột bắt buộc

```csv
source_id,dataset_id,publisher,source_url,download_date,license,original_format,local_format,crs_original,crs_local,aoi,transformation,provenance_type,validation_status,notes
```

Các giá trị `provenance_type`: `PUBLIC_ORIGINAL`, `PUBLIC_DERIVED`, `SYNTHETIC`, `SYNTHETIC_FROM_PUBLIC`. Không ghi dữ liệu chuyển đổi là bản gốc.

### 5.2. Giữ tính nhất quán không gian

Có hai cách hợp lệ:

- **Cách A (khuyến nghị):** chọn 01 địa bàn mỏ thật cho lớp pit polygon và DEM cùng khu vực; vẽ các lớp nội bộ mỏ **mô phỏng** bên trong/phù hợp khu vực đó; phân loại rõ mọi lớp nào là mô phỏng.
- **Cách B:** dùng các bộ dữ liệu public ở nhiều quốc gia như các **ca tương thích độc lập**, còn demo tích hợp mỏ dùng trọn bộ synthetic có một CRS chung.

Không ghép bừa ranh giới mỏ Australia với DEM Việt Nam thành một dataset có ý nghĩa khai thác.

---

## 6. Mô hình trích xuất và chất lượng — đề xuất kỹ thuật

### 6.1. Metadata JSON chuẩn hóa

Ví dụ cấu trúc, các giá trị dưới đây **chỉ minh họa** (không phải output của dữ liệu đã tải):

```json
{
  "schema_version": "1.0",
  "identification": {
    "dataset_id": "qld-pit-sample",
    "layer_name": "pit",
    "source_file": "qld_pit_sample.geojson",
    "format": "GeoJSON",
    "provenance_type": "PUBLIC_ORIGINAL",
    "source_url": "https://spatial-gis.information.qld.gov.au/arcgis/rest/services/GeoscientificInformation/AbandonedMines/MapServer/85"
  },
  "spatial_reference": {
    "authority": "EPSG",
    "code": null,
    "wkt": null,
    "status": "TO_BE_DETECTED"
  },
  "extent": {"bbox": null, "bbox_crs": null},
  "vector": {
    "geometry_type": null,
    "has_z": null,
    "feature_count": null,
    "fields": []
  },
  "raster": null,
  "statistics": {},
  "quality": {
    "checks": [],
    "error_count": 0,
    "warning_count": 0
  },
  "processing": {
    "extraction_mode": "full_or_sampled",
    "tool_version": "0.1.0",
    "processed_at": null
  }
}
```

**Nguyên tắc thiết kế:** nếu không có dữ liệu thì ghi `null`/`unknown`, không phát minh EPSG; có `source_url` và `processing` để truy vết; phân biệt `dataset` nhiều layer (GPKG) với một layer; nếu thống kê xấp xỉ phải ghi `approximate=true`, `sample_size`, `method`.

### 6.2. Danh mục luật QA cần triển khai

| Mã | Kiểm tra | Kết quả mặc định | Ghi chú |
|---|---|---|---|
| V01 | CRS không khai báo | WARNING | Không tự gán EPSG:4326 |
| V02 | Geometry rỗng | ERROR hoặc WARNING theo profile | Đếm chính xác |
| V03 | Geometry không hợp lệ | ERROR | Lưu lý do nếu thư viện hỗ trợ |
| V04 | Geometry type không khớp kỳ vọng | WARNING | Có cấu hình kiểu được phép |
| V05 | NULL ở trường bắt buộc | ERROR | Chỉ trường `required` |
| V06 | ID nghiệp vụ trùng | ERROR | Cột ID do profile chỉ định |
| V07 | Thiếu file phụ SHP | ERROR | `.shp/.shx/.dbf`, CRS cảnh báo nếu thiếu `.prj` |
| R01 | Thiếu CRS raster | WARNING | Riêng CRS và geotransform |
| R02 | Thiếu georeference | WARNING/ERROR theo mục tiêu | Đừng nhầm pixel CRS với georeference |
| R03 | Có NoData | INFO | Chỉ lỗi khi vượt tỷ lệ ngưỡng cấu hình |
| R04 | Kích thước/band bất thường | WARNING | Ngưỡng định nghĩa trước |
| R05 | Resolution ngoài ngưỡng | WARNING | Kiểm tra đơn vị CRS |
| B01 | File không đọc được | ERROR | Tiếp tục xử lý file khác |
| B02 | Định dạng không hỗ trợ | UNSUPPORTED | Không tính là metadata sai |

Lỗi metadata kỹ thuật và lỗi phù hợp nghiệp vụ phải có nhóm riêng. **Không kiểm tra độ dốc đường vận tải, bề rộng bench hoặc độ sâu khoan như một tính chất GIS phổ quát** nếu không có luật nghiệp vụ và ground truth riêng.

### 6.3. Kiến trúc phần mềm tối giản

```text
Input directory
   -> File Discovery & Format Detection
   -> Adapter Vector (OGR) / Raster (GDAL)
   -> Unified Metadata Normalizer
   -> Profile-based Quality Rules
   -> JSON Serializer + HTML Report
   -> Batch Summary, Exit/Warning Log, Performance Metrics
```

Stack: Python + GDAL/OGR (nền tảng chính), có thể bổ sung GeoPandas, Shapely, PyProj, Rasterio; QGIS dùng đối chứng. Không bắt buộc máy chủ web, PostGIS hay AI. Nên ưu tiên CLI hoạt động đúng và có test trước khi phát triển giao diện.

### 6.4. Dùng GDAL đúng vai trò, tránh đề tài chỉ bọc lệnh

Các lệnh tham chiếu:

```bash
ogrinfo -so -al data.gpkg
ogrinfo -json data.gpkg
ogrinfo -so -al data.shp
gdalinfo -json dem.tif
gdalinfo -stats dem.tif
```

`ogrinfo -json` khả dụng từ GDAL 3.7; môi trường cũ phải kiểm tra phiên bản. `gdalinfo -stats` có thể tính lại thống kê, tốn tài nguyên với raster lớn; thời gian đo cần tách loại thống kê chính xác và xấp xỉ. Không mặc nhiên lấy output GDAL làm toàn bộ sản phẩm: đóng góp phần mềm nằm ở **chuẩn hóa một schema nhất quán**, truy vết nguồn, **luật QA có profile**, xử lý batch bền vững và báo cáo/đánh giá tự động.

Tài liệu GDAL:
- https://gdal.org/en/stable/programs/ogrinfo.html
- https://gdal.org/en/stable/programs/gdalinfo.html

---

## 7. Phân tích tính khả thi theo từng nhóm năng lực

Bảng sau là **ước lượng chuyên môn**, không phải kết quả benchmark đo được.

| Hạng mục | Mức khả thi 14 tuần | Điều kiện / nhận xét |
|---|---|---|
| Đọc SHP, GPKG, GeoJSON | **Rất cao** | GDAL/OGR hỗ trợ; cần xử lý multi-layer GPKG và SHP sidecars |
| Đọc GeoTIFF | **Rất cao** | GDAL hỗ trợ; thu một raster thực |
| CRS/extent/schema/count | **Rất cao** | Đảm bảo phân biệt null/unknown, tránh ép CRS |
| Hình học không hợp lệ/rỗng | **Cao** | Kiểm tra từng feature, giới hạn tài nguyên |
| NULL/duplicate ID | **Cao** | Phải có cấu hình trường khóa và required |
| NoData/raster statistic | **Cao** | Cần quy tắc rõ ràng để tránh false positives |
| Chuẩn hóa metadata JSON | **Cao** | Phải khóa schema trong tuần 2 |
| Batch hàng trăm tệp | **Cao** | Kiểm thử streaming/log/lỗi file; không chạy toàn bộ dataset khổng lồ |
| Báo cáo HTML | **Cao** | Ưu tiên static report trước GUI |
| Metadata ngữ nghĩa mỏ | **Trung bình** | Chỉ hỗ trợ qua profile/tên lớp/nhập tay, không AI tự suy đoán |
| Dữ liệu công khai của moong | **Cao** | D01/D02/D03 có nguồn rõ |
| Bench/haul road/blast hole thực | **Thấp** | Không đặt thành điều kiện nghiệm thu |
| Kiểm chứng trên mỏ đang khai thác | **Phụ thuộc doanh nghiệp** | Không bắt buộc |
| Chuẩn ISO 19115/19157 đầy đủ | **Thấp trong 14 tuần** | Chỉ tham khảo khái niệm, không tuyên bố tuân thủ đầy đủ |
| Giao diện web đa người dùng | **Thấp–trung bình** | Ngoài phạm vi mặc định |

**Đề xuất xếp loại:** mức khả thi tổng thể **cao (có điều kiện)**. Điểm khó chủ yếu là quản lý nguồn dữ liệu/provenance, biểu diễn CRS đúng, kiểm thử đủ độc lập và tránh làm sai ngữ nghĩa của dữ liệu mỏ; không phải việc đọc tệp.

### 7.1. Những rủi ro làm sai kết luận khoa học

1. Dùng **synthetic-only** rồi tuyên bố công cụ hoạt động tốt trên dữ liệu mỏ thật.
2. Nhầm **mining lease polygon** với **moong/pit**.
3. Lấy `NoData > 0` làm lỗi không phân biệt vùng ngoài footprint.
4. Bỏ `.prj` rồi mặc định tọa độ là WGS84.
5. Đếm `fid` trùng giữa hai tệp GPKG khác nhau là lỗi toàn cục trong khi `fid` chỉ unique nội bộ tệp; cần dùng `index_n`/khóa chuẩn hóa tùy nguồn.
6. Đo thời gian `ogrinfo -so` rồi suy diễn thành thời gian kiểm tra geometry toàn bộ.
7. Ghi dữ liệu vệ tinh hoặc DEM 30 m là cơ sở đủ chính xác để thiết kế bench.
8. Viết JSON bằng cách sao chép output `gdalinfo` rồi gọi là chuẩn hóa; thiếu mapping, quality profile và batch.
9. Trộn bộ dữ liệu có các CRS khác nhau nhưng tính diện tích/độ dài theo độ địa lý, không chuyển sang CRS phù hợp.
10. Dùng metadata bên ngoài như tên mỏ/trạng thái khai thác làm ground truth cho chất lượng hình học nếu không có liên kết chuẩn.

---

## 8. Chốt phương pháp validation: 3 tầng

**Tầng T1: Ground truth synthetic.** Tạo dữ liệu có kết quả biết trước, đo đúng/sai theo field và theo QA flag. Tất cả bài kiểm tra quy tắc V/R phải có tối thiểu một ca PASS và một ca FAIL/Warning hợp lệ.

**Tầng T2: Dữ liệu giống thật.** Kết hợp DEM thật và lớp nội bộ mỏ mô phỏng, dựng pipeline với nhiều định dạng và nhiều lớp. Đảm bảo một AOI chung, CRS nhất quán/biến đổi được và có metadata nguồn.

**Tầng T3: Public independent.** D01 + D02/D03 + DEM D06/D07 (có thể thêm D08) để đối chứng. Đây là dữ liệu **không do sinh viên tự sinh**, nhưng không nhất thiết là toàn bộ dữ liệu của cùng một mỏ.

### 8.1. Chỉ số đề xuất (ngưỡng nghiệm thu do người hướng dẫn có thể điều chỉnh)

| Chỉ số | Cách tính / phạm vi | Mục tiêu đề xuất |
|---|---|---|
| Format coverage | Số format đọc được / 4 format bắt buộc | 4/4 |
| Metadata field correctness | Trường output đúng theo oracle / trường có thể kiểm chứng | ≥ 95% trên synthetic |
| QA detection recall | TP/(TP+FN) đối với lỗi cài vào dữ liệu | ≥ 90% cho các luật bắt buộc |
| QA precision | TP/(TP+FP) trên bộ ca đã gán nhãn | ≥ 90% |
| Batch success rate | Số file hợp lệ xử lý thành công / tổng file hợp lệ | ≥ 95%, có report lỗi riêng |
| Crash isolation | Một file hỏng không làm mất kết quả file khác | Bắt buộc |
| Public data verification | Dùng bộ dữ liệu ngoài từ ≥ 2 nguồn độc lập, trong đó ≥ 1 nguồn mining-specific | Bắt buộc |
| Reproducibility | Có version, source URLs, lệnh chạy, golden output | Bắt buộc |

**Định nghĩa TP/FP/TN/FN:** chỉ tính trên các luật và trường hợp đã xác định expected label; nếu trường không bắt buộc thì NULL không bị gán lỗi. Đo precision/recall cho từng loại kiểm tra và micro-average; tránh gộp tất cả thành một con số che khuất lỗi nghiêm trọng.

### 8.2. So sánh kết quả độc lập

- Vector: `ogrinfo`, QGIS **Layer Properties**, Processing > Check validity; đối chiếu số feature, thuộc tính, extent và CRS.
- Raster: `gdalinfo`, QGIS Raster Information; đối chiếu pixel size, raster size, band count, NoData và CRS.
- Schema JSON: dùng JSON Schema validator; kiểm tra `null`, kiểu số và tính ổn định giữa các format.
- Benchmark: cùng máy, ghi phiên bản OS, Python/GDAL, RAM/CPU; thực hiện lặp lại, báo cáo median/p95 hoặc ít nhất min/median/max, không lấy một lần chạy duy nhất làm đại diện.

---

## 9. Nhiệm vụ thu thập dữ liệu cho sinh viên trong 2 tuần đầu

### Tuần 1 — khảo sát và thử tải

**Bắt buộc:**

- [ ] Mở D01, xem REST schema, lấy **100 feature** mẫu vào GeoJSON; đối chiếu QGIS.
- [ ] Tải D02 (21,7 MB file nén theo trang công bố); giải nén, báo tên layer/CRS/feature count, 10 trường đầu tiên.
- [ ] Chọn 01 DEM từ D06 hoặc D07, lấy mẫu GeoTIFF có phạm vi rõ, ghi pixel resolution.
- [ ] Lập `sources.csv`; mỗi dữ liệu ghi license, tác giả, ngày tải, URL, checksum nếu có, `provenance_type`.
- [ ] Ghi screenshot QGIS và terminal các lệnh `ogrinfo` / `gdalinfo`.

**Không bắt buộc ở tuần 1:** D03 320 MB, D04 32,2 GB, toàn bộ OSM Việt Nam, kho ảnh Landsat lớn.

### Tuần 2 — chốt schema và xây test plan

- [ ] Chốt JSON metadata schema v1, có phân biệt vector/raster.
- [ ] Chốt các QA rule V01–V07/R01–R05 với điều kiện PASS/FAIL/INFO.
- [ ] Chốt lớp nào là **public original** và lớp nào phải **synthetic**.
- [ ] Có ít nhất 01 test mẫu cho mỗi format mục tiêu; nếu chưa có GPKG thật thì chuyển D01 từ GeoJSON sang GPKG bằng QGIS và ghi `PUBLIC_DERIVED`.
- [ ] Viết bảng expected results cho ít nhất 15 ca kiểm thử synthetic ban đầu.
- [ ] Báo cáo việc các URL thực tế có tải được hay không; liệt kê lỗi truy cập/đăng ký/giấy phép thay vì bỏ qua.

**Sản phẩm nộp trong 2 tuần:** `DATA_SOURCE_SURVEY.md`, `sources.csv`, `DATA_DICTIONARY.md`, `metadata.schema.json`, `QA_RULES.md`, `TEST_PLAN.md`, 3–5 tệp mẫu và các lệnh tái lập. Giảng viên phê duyệt trước khi code toàn bộ parser.

---

## 10. Liên hệ với kế hoạch 14 tuần — có cần thay đổi không?

**Không cần thay đổi các mốc chính.** Điều chỉnh nhẹ thời điểm lấy dữ liệu thật: thay vì chờ đến tuần 10, cần thử D01/D02/DEM **ngay trong tuần 1–2** để sớm phát hiện lỗi đọc định dạng và quyền truy cập. Kiểm thử dữ liệu ngoài toàn diện vẫn diễn ra ở tuần 10.

| Tuần | Mốc theo kế hoạch | Điều chỉnh / bằng chứng dữ liệu |
|---|---|---|
| 1 | Khảo sát | Lấy sample D01/D02; ghi data provenance và license |
| 2 | JSON schema | Đối chiếu metadata trường thật với schema dự kiến |
| 3 | Synthetic dataset | Tạo ground truth với ≥5 vector layer + 1 raster |
| 4 | Vector extractor | Test trên synthetic + D01 (GeoJSON) + D02 (SHP) |
| 5 | Raster extractor | Test trên DEM D06/D07 |
| 6 | Normalize | Một schema chung; phân biệt source/provenance |
| 7 | Vector QA | Synthetic lỗi + quan sát dữ liệu ngoài |
| 8 | Raster QA | Synthetic và DEM thật, không coi mọi NoData là lỗi |
| 9 | Realistic open-pit | Dùng một AOI/CRS có chủ đích; các lớp nội bộ ghi SYNTHETIC |
| 10 | External validation | D01, D02; bổ sung D03/D08 nếu đủ thời gian |
| 11 | JSON/HTML/UI | Hiển thị nguồn, tình trạng kiểm tra, cảnh báo |
| 12 | Batch/performance | Cắt tập vừa/nhỏ, có test nhiều file |
| 13 | QA/report | Báo độ chính xác, precision/recall, giới hạn |
| 14 | Nghiệm thu/demo | Demo 1 bộ synthetic có lỗi và 1 bộ public independent |

---

## 11. Quyết định chuyên môn đề xuất cho giảng viên

1. **Chấp nhận triển khai đề tài**, với tiêu chí đạt cử nhân là extractor + normalization + quality rules + batch + báo cáo + validation 3 tầng.
2. **Không bắt buộc dữ liệu nội bộ mỏ** và không buộc sinh viên phải tìm tất cả các lớp đặc thù trên Internet.
3. **D01 Queensland Pit và D02 Zenodo 24.605 polygon là hai nguồn ưu tiên phải thử đầu tiên**; nên có tối thiểu một nguồn raster công khai.
4. **Lấy dữ liệu ngoài từ tuần 1–2** thay vì chờ đến tuần 10.
5. **Bắt buộc provenance/license**: không trộn lớp mô phỏng với dữ liệu thật mà không đánh dấu.
6. **Tránh đề tài thành một script gọi `gdalinfo`/`ogrinfo`**: sản phẩm riêng phải có JSON schema chuẩn, kiểm tra chất lượng theo rule, báo cáo batch và đánh giá định lượng.
7. **Đóng băng phạm vi tuần 2**. Nếu còn dư thời gian mới thêm semantic profile cho `pit_boundary`, `bench`, `haul_road`, hoặc bổ sung một nguồn public lớn; không thêm mô hình 3D trong phiên bản cử nhân.

### 11.1. Quyết định Go/No-go sớm

**Go khi kết thúc tuần 2 nếu:** mở được ≥1 polygon mỏ public, ≥1 DEM thực, đọc được ít nhất một SHP/GPKG/GeoJSON và GeoTIFF (có thể kết hợp nguồn public với synthetic), schema JSON đã thống nhất, có ca QA mẫu và nguồn dẫn.

**Nếu không lấy được D01/D02:** vẫn có thể tiếp tục về mặt kỹ thuật với synthetic + OSM/DEM, nhưng phải báo tình trạng rủi ro **validation mining-specific**, tìm nguồn mining polygon thay thế trước tuần 10. Không được ghi "đã kiểm thử trên moong thật" khi không có bằng chứng dữ liệu mỏ.

---

## 12. Phân loại tài liệu tham khảo và đường dẫn gốc

**Nguồn dữ liệu khai khoáng đặc thù:**

1. Queensland Pit polygon REST: https://spatial-gis.information.qld.gov.au/arcgis/rest/services/GeoscientificInformation/AbandonedMines/MapServer/85
2. Queensland Mining Lease REST: https://spatial-gis.information.qld.gov.au/arcgis/rest/services/Economy/CurrentQldResourceAuthorities/FeatureServer/120
3. Tang et al. geodatabase: https://zenodo.org/records/5091250
4. Tang & Werner mining footprint: https://zenodo.org/records/7894216
5. Cheng et al. global mine land use/cover: https://zenodo.org/records/15726306
6. Công trình mô tả dataset mới: https://www.nature.com/articles/s41597-026-06681-x
7. Global Coal Mine Tracker: https://globalenergymonitor.org/projects/global-coal-mine-tracker

**Nguồn raster và GIS cơ sở:**

8. Copernicus DEM: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
9. Cập nhật quyền truy cập view service GLO-30, 17/07/2026: https://dataspace.copernicus.eu/news/2026-7-17-copernicus-dem-30m-view-service-license-acceptance
10. USGS The National Map: https://www.usgs.gov/the-national-map-data-delivery/gis-data-download
11. USGS Landsat: https://www.usgs.gov/landsat-missions/landsat-data-access
12. USGS EarthExplorer: https://earthexplorer.usgs.gov/
13. Geofabrik Vietnam: https://download.geofabrik.de/asia/vietnam.html
14. Geofabrik licensing: https://www.geofabrik.de/data/download.html
15. Natural Earth: https://www.naturalearthdata.com/downloads/

**Công cụ và tiêu chuẩn tham khảo:**

16. GDAL `ogrinfo`: https://gdal.org/en/stable/programs/ogrinfo.html
17. GDAL `gdalinfo`: https://gdal.org/en/stable/programs/gdalinfo.html
18. OGC STAC overview: https://www.ogc.org/standards/stac/
19. Tham khảo khung ISO 19115/19157 qua OGC report: https://docs.ogc.org/per/26-005r1.html

> **Ghi chú đối với sinh viên:** ISO 19115 (metadata), ISO 19157 (data quality) và STAC có thể dùng làm nền tảng tham khảo cho cấu trúc thuật ngữ. Đề tài này chỉ thiết kế JSON profile nội bộ, **không tuyên bố đạt chuẩn ISO hoặc STAC** nếu chưa có ánh xạ/conformance testing tương ứng. Lưu tên tài liệu nguồn, ngày truy cập, bản quyền và DOI khi viết luận văn.

---

## 13. Checklist nghiệm thu bộ dữ liệu gửi cho giảng viên

- [ ] Có ít nhất 1 lớp polygon **moong hoặc mine footprint công khai thật** và nguồn URL.
- [ ] Có ít nhất 1 **raster DEM thật** và thông tin CRS/resolution.
- [ ] Có mẫu SHP, GPKG, GeoJSON, GeoTIFF với xuất xứ rõ.
- [ ] Có ít nhất 5 lớp vector + 1 raster synthetic để demo nghiệp vụ mỏ.
- [ ] Có ≥15 ca lỗi/kiểm tra synthetic với expected outcomes.
- [ ] Không khẳng định `mining lease` = `pit boundary`.
- [ ] Dữ liệu dẫn xuất gắn nhãn `PUBLIC_DERIVED`, dữ liệu giả lập gắn nhãn `SYNTHETIC`.
- [ ] Có `sources.csv` và ghi chú license của từng nguồn.
- [ ] Có screenshot QGIS, lệnh `ogrinfo/gdalinfo`, file kết quả JSON.
- [ ] Có benchmark trên tập dữ liệu vừa sức máy sinh viên.
- [ ] Có phần giới hạn đánh giá: chưa xác thực với dữ liệu đo đạc chi tiết mỏ đang khai thác.

**Kết luận cuối:** phương án phối hợp *dữ liệu moong công khai + DEM thật + lớp mỏ nội bộ mô phỏng có ground truth* là phương án hợp lý nhất về giá trị học thuật, độ khả thi kỹ thuật và tính chủ động trong 14 tuần.
