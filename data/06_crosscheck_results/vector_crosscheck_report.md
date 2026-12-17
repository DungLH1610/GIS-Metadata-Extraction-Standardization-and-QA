# Kết quả Đối chiếu Chéo Nhóm Vector (Tool JSON vs. `ogrinfo` — Tuần 11)

- **Tổng số tệp mẫu / lớp đối chiếu:** 6 tệp / 15 lớp Vector
- **Số lớp khớp hoàn toàn (5/5 tiêu chí):** **15/15**
- **Tỷ lệ khớp cấp trường tiêu chí:** **75/75 (100.00%)**
- **Ngưỡng dung sai tọa độ Extent:** $\pm 10^{-4}$
- **Log gốc độc lập:** `data/06_crosscheck_results/raw_logs/V1_ogrinfo.txt` … `V6_ogrinfo.txt`

| Mã | Tệp dữ liệu | Lớp (Layer) | CRS | Geom & Z | Feature Count | Extent | Fields | Kết luận | Ghi chú |
| :---: | --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| V1 | `openpit_realistic_layers.gpkg` | `mine_boundary` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=1, Z=False |
| V1 | `openpit_realistic_layers.gpkg` | `pit_boundary` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=1, Z=False |
| V1 | `openpit_realistic_layers.gpkg` | `benches` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=8, Z=False |
| V1 | `openpit_realistic_layers.gpkg` | `waste_dumps` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=1, Z=False |
| V1 | `openpit_realistic_layers.gpkg` | `haul_roads` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=6, Z=False |
| V1 | `openpit_realistic_layers.gpkg` | `survey_points` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=12, Z=True |
| V2 | `stockpiles.shp` | `stockpiles` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=2, Z=False |
| V3 | `blast_holes.geojson` | `blast_holes` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:32648, n=30, Z=False |
| V4 | `ha_tu_osm_roads_water.gpkg` | `roads` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:4326, n=612, Z=False |
| V4 | `ha_tu_osm_roads_water.gpkg` | `waterways` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:4326, n=20, Z=False |
| V5 | `ha_tu_planning_history.gpkg` | `planning_2023` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:3405, n=1, Z=False |
| V5 | `ha_tu_planning_history.gpkg` | `vertices_2023` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:3405, n=7, Z=False |
| V5 | `ha_tu_planning_history.gpkg` | `planning_2024` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:3405, n=1, Z=False |
| V5 | `ha_tu_planning_history.gpkg` | `vertices_2024` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:3405, n=9, Z=False |
| V6 | `ha_tu_environment_points.gpkg` | `environment_points` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | CRS=EPSG:5899, n=4, Z=False |
