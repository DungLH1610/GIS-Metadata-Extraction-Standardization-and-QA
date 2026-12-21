# Kết quả Đánh giá Tự động Bộ ca Kiểm thử Lỗi (Tuần 8)

- **Tổng số ca kiểm thử:** 21
- **Số ca khớp hoàn toàn (Status + Rules):** 21/21
- **Chỉ số phát hiện lỗi (Micro-average):** TP = 23, FP = 0, TN = 2, FN = 0
- **Độ chính xác (Precision):** **100.00%** (Ngưỡng mục tiêu: $\ge 90\%$)
- **Độ nhạy (Recall):** **100.00%** (Ngưỡng mục tiêu: $\ge 90\%$)
- **Cô lập lỗi (Crash Isolation):** **100%** (xử lý trọn 21/21 tệp không sập tiến trình)

| Mã ca | Tệp kiểm thử | Trạng thái kỳ vọng | Trạng thái thực tế | Luật kỳ vọng | Luật thực tế | Kết quả |
| :---: | --- | :---: | :---: | :---: | :---: | :---: |
| EC01 | `vector_errors/v_clean_baseline.gpkg` | PASS | PASS | — | — | **KHỚP** |
| EC02 | `vector_errors/v_missing_crs.gpkg` | WARNING | WARNING | R01 | R01 | **KHỚP** |
| EC03 | `vector_errors/v_empty_geom.gpkg` | ERROR | ERROR | RV01 | RV01 | **KHỚP** |
| EC04 | `vector_errors/v_invalid_polygon.gpkg` | ERROR | ERROR | RV02 | RV02 | **KHỚP** |
| EC05 | `vector_errors/v_mixed_geom.geojson` | WARNING | WARNING | RV03 | RV03 | **KHỚP** |
| EC06 | `vector_errors/v_null_required.gpkg` | ERROR | ERROR | RV04 | RV04 | **KHỚP** |
| EC07 | `vector_errors/v_duplicate_id.gpkg` | ERROR | ERROR | RV05 | RV05 | **KHỚP** |
| EC08 | `vector_errors/v_shp_missing_prj.shp` | WARNING | WARNING | R01, RV06 | R01, RV06 | **KHỚP** |
| EC09 | `vector_errors/v_shp_missing_dbf.shp` | ERROR | ERROR | RV06 | RV06 | **KHỚP** |
| EC10 | `vector_errors/v_multi_errors.gpkg` | ERROR | ERROR | R01, RV01, RV02 | R01, RV01, RV02 | **KHỚP** |
| EC11 | `raster_errors/r_clean_dem.tif` | PASS | PASS | — | — | **KHỚP** |
| EC12 | `raster_errors/r_partial_nodata.tif` | PASS | PASS | RR03 | RR03 | **KHỚP** |
| EC13 | `raster_errors/r_missing_crs.tif` | WARNING | WARNING | R01 | R01 | **KHỚP** |
| EC14 | `raster_errors/r_missing_georef.tif` | ERROR | ERROR | R01, RR01 | R01, RR01 | **KHỚP** |
| EC15 | `raster_errors/r_abnormal_res.tif` | WARNING | WARNING | RR02 | RR02 | **KHỚP** |
| EC16 | `raster_errors/r_high_nodata_95.tif` | WARNING | WARNING | RR03 | RR03 | **KHỚP** |
| EC17 | `raster_errors/r_all_nodata_100.tif` | ERROR | ERROR | RR03 | RR03 | **KHỚP** |
| EC18 | `raster_errors/r_constant_flat.tif` | WARNING | WARNING | RR04 | RR04 | **KHỚP** |
| EC19 | `system_errors/s_corrupt_raster.tif` | ERROR | ERROR | B01 | B01 | **KHỚP** |
| EC20 | `system_errors/s_corrupt_geojson.geojson` | ERROR | ERROR | B01 | B01 | **KHỚP** |
| EC21 | `system_errors/s_unsupported_doc.txt` | UNSUPPORTED | UNSUPPORTED | B02 | B02 | **KHỚP** |
