# Bảng Đánh giá Tương thích Dữ liệu Công khai Ngoài hệ thống (Tầng 3 — Tuần 10)

- **Thư mục nguồn:** `data/ha_tu_gis_pilot_v1/data/03_public`
- **Tổng tệp GIS quét:** 5
- **Tổng bản ghi trích xuất:** 9 (Vector: 7, Raster: 2, Lỗi cấp tệp/QA ERROR: 0)
- **Tệp không hỗ trợ:** 0

| Dataset / Layer | Format | CRS (EPSG) | Quy mô (Features / Pixels) | Result | Problem / Ghi nhận QA |
| --- | :---: | :---: | --- | :---: | --- |
| `ha_tu_copernicus_glo30` | GeoTIFF | `EPSG:4326` | 252×234 px, 1 band | **PASS** | Không phát hiện lỗi |
| `ha_tu_worldcover_2021` | GeoTIFF | `EPSG:4326` | 840×780 px, 1 band | **PASS** | Không phát hiện lỗi |
| `ha_tu_environment_points` / `environment_points` | GeoPackage | `EPSG:5899` | 4 features (Point) | **PASS** | Không phát hiện lỗi |
| `ha_tu_osm_roads_water` / `roads` | GeoPackage | `EPSG:4326` | 612 features (MultiLineString) | **PASS** | Không phát hiện lỗi |
| `ha_tu_osm_roads_water` / `waterways` | GeoPackage | `EPSG:4326` | 20 features (MultiLineString) | **PASS** | Không phát hiện lỗi |
| `ha_tu_planning_history` / `planning_2023` | GeoPackage | `EPSG:3405` | 1 features (Polygon) | **PASS** | Không phát hiện lỗi |
| `ha_tu_planning_history` / `vertices_2023` | GeoPackage | `EPSG:3405` | 7 features (Point) | **PASS** | Không phát hiện lỗi |
| `ha_tu_planning_history` / `planning_2024` | GeoPackage | `EPSG:3405` | 1 features (Polygon) | **PASS** | Không phát hiện lỗi |
| `ha_tu_planning_history` / `vertices_2024` | GeoPackage | `EPSG:3405` | 9 features (Point) | **PASS** | Không phát hiện lỗi |
