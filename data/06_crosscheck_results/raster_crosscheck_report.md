# Kết quả Đối chiếu Chéo Nhóm Raster (Tool JSON vs. `gdalinfo -json -stats` — Tuần 11)

- **Tổng số tệp Raster đối chiếu:** 4 tệp (`R1–R4`, phủ đủ 3 tầng dữ liệu)
- **Số tệp khớp hoàn toàn (7/7 tiêu chí):** **4/4**
- **Tỷ lệ khớp cấp trường tiêu chí:** **28/28 (100.00%)**
- **Ngưỡng dung sai số thực (Extent, Pixel Size, Min/Max):** $\pm 10^{-4}$
- **Log gốc độc lập:** `data/06_crosscheck_results/raw_logs/R1_gdalinfo.json` … `R4_gdalinfo.json`

| Mã | Tệp Raster | CRS | Kích thước & Band | Data Type | NoData | Pixel Size | Extent | Min / Max | Kết luận | Ghi chú |
| :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| R1 | `dem_khu_mo.tif` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | EPSG:3857, 4269x3113, Int16, [15.0, 4338.0] |
| R2 | `mo_ha_tu.tiff` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | EPSG:32648, 2348x2500, Float32, [-75.9947, 347.148] |
| R3 | `ha_tu_copernicus_glo30.tif` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | EPSG:4326, 252x234, Float32, [-107.636, 446.1493] |
| R4 | `ha_tu_worldcover_2021.tif` | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | KHỚP | **KHỚP** | EPSG:4326, 840x780, Byte, [10.0, 95.0] |
