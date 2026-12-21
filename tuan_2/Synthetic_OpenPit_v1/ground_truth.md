## I. DỮ LIỆU VECTOR (Synthetic_OpenPit_v1.gpkg)
- Provenance: SYNTHETIC

### 1. Lớp: mine_boundary
- Định dạng: GeoPackage (.gpkg)
- Geometry type: Polygon (has_z: false)
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Extent (Bounding Box): xmin=-36490896.0, ymin=11638536.0, xmax=-14130236.0, ymax=27355142.0
- Feature count (Số đối tượng): 1
- Fields (Tên trường & kiểu dữ liệu): fid (Integer64 - Primary Key), ten_mo (String)
### 2. Lớp: pit_boundary
- Định dạng: GeoPackage (.gpkg)
- Geometry type: Polygon (has_z: false)
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Extent (Bounding Box): xmin=-5773626.5, ymin=17383950.0, xmax=-2586776.5, ymax=20420928.0
- Feature count (Số đối tượng): 1
- Fields (Tên trường & kiểu dữ liệu): fid (Integer64 - Primary Key)
### 3. Lớp: haul_roads
- Định dạng: GeoPackage (.gpkg)
- Geometry type: LineString (has_z: false)
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Extent (Bounding Box): xmin=-5765738.5, ymin=17407616.0, xmax=-2539447.25, ymax=20444590.0
- Feature count (Số đối tượng): 1
- Fields (Tên trường & kiểu dữ liệu): fid (Integer64 - Primary Key), road_id (Integer), width (Real), slope (Real), status (String)

### 4. Lớp: blast_holes
- Định dạng: GeoPackage (.gpkg)
- Geometry type: Point (has_z: false)
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Extent (Bounding Box): xmin=-4913808.0, ymin=18661846.0, xmax=-4377407.5, ymax=19269242.0
- Feature count (Số đối tượng): 3
- Fields (Tên trường & kiểu dữ liệu): fid (Integer64 - Primary Key), hole_id (Integer), depth (Real), diameter (Real), elevation (Real)

### 5. Lớp: stockpiles
- Định dạng: GeoPackage (.gpkg)
- Geometry type: Polygon (has_z: false)
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Extent (Bounding Box): xmin=-2839200.5, ymin=17190688.0, xmax=-2184476.25, ymax=18129392.0
- Feature count (Số đối tượng): 1
- Fields (Tên trường & kiểu dữ liệu): fid (Integer64 - Primary Key)

### 6. Lớp: benches
- Định dạng: GeoPackage (.gpkg)
- Geometry type: Polygon (has_z: false)
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Extent (Bounding Box): xmin=-6128598.0, ymin=16855438.0, xmax=-5126790.0, ymax=18306878.0
- Feature count (Số đối tượng): 1
- Fields (Tên trường & kiểu dữ liệu): fid (Integer64 - Primary Key)

## II. DỮ LIỆU RASTER (dem_khu_mo.tif)
- Định dạng: GeoTIFF (.tif) - GDAL Driver: GTiff (Nén: DEFLATE)
- Đường dẫn: D:\2026.1\ĐATN\tuan_2\dem_khu_mo.tif
- Dung lượng: 17.06 MB
- CRS / Mã EPSG: EPSG:3857 - WGS 84 / Pseudo-Mercator (Projected, đơn vị: meters)
- Dimensions (Width x Height): 4269 x 3113
- Band count: 1
- Data type: Int16 (Sixteen bit signed integer)
- Pixel Resolution (Độ phân giải): X = 90.0, Y = -89.99579177642138461 (xấp xỉ 90m x 90m)
- Origin (Góc trên trái): (-13442488.3428, 4668371.5775)
- Extent (Bounding Box): xmin=-13442488.3428, ymin=4388214.6777, xmax=-13058278.3428, ymax=4668371.5775
- NoData value: null (n/a - không khai báo)
- Min / Max value (Band 1): min=25, max=4305
- Thống kê cơ bản (Band 1): mean=1582.836872179, stddev=947.21189815228 (valid_percent=100%, approximate=true)

## III. DỮ LIỆU RASTER THỰC TẾ (mo_ha_tu.tiff)
- Định dạng: GeoTIFF (.tiff) - GDAL Driver: GTiff (Nén: DEFLATE)
- Đường dẫn: D:\2026.1\ĐATN\tuan_2\mo_ha_tu.tiff
- Dung lượng: 13.15 MB
- CRS / Mã EPSG: EPSG:32648 - WGS 84 / UTM zone 48N (Projected, đơn vị: meters)
- Dimensions (Width x Height): 2348 x 2500
- Band count: 1
- Data type: Float32 (Thirty two bit floating point)
- Pixel Resolution (Độ phân giải): X = 1.771663583049374546, Y = -1.782890005999989702 (xấp xỉ 1.77m x 1.78m)
- Origin (Góc trên trái): (721700.8688, 2324772.2495)
- Extent (Bounding Box): xmin=721700.8688, ymin=2320315.0245, xmax=725860.7349, ymax=2324772.2495
- NoData value: null (n/a - không khai báo)
- Min / Max value (Band 1): min=-75.9947052002, max=335.4983215332
- Thống kê cơ bản (Band 1): mean=163.89131052241, stddev=91.847710242964 (valid_percent=64.4%, approximate=true)
