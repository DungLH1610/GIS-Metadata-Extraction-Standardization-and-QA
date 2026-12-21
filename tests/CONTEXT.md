# Context kiểm thử và môi trường

Xác minh ngày 2026-12-21 tại gốc repository. **41 test PASS, 0 skip**; bộ 21 ca lỗi chạy mới khớp **21/21**, TP=23, FP=0, TN=2, FN=0.

## Chạy test

Nếu Python trên PATH đã có `osgeo` và `numpy`:

```powershell
python -B -X utf8 -m unittest discover -s tests -v
python -B -X utf8 -m unittest discover -s tests -p "test_vector_quality_checker.py" -v
```

Trên máy đã rà soát, `python`/`conda` không có trên PATH và chưa tìm thấy `gis_env`. Runtime QGIS sau đã chạy thành công:

```powershell
& 'C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat' -B -X utf8 -m unittest discover -s tests -v
```

Python **3.12.16**, GDAL **3.13.3**, NumPy **2.5.4** là phiên bản trả về từ runtime này. Đường dẫn phụ thuộc máy; kiểm tra tồn tại trước khi dùng. Miniconda base trên máy là Python 3.9.12, không có `osgeo`/NumPy, không dùng để kết luận code GIS bị lỗi. Chưa có `environment.yml` trong repo.

## Chọn test theo thay đổi

| File | Số test | Phạm vi / fixture |
| --- | ---: | --- |
| [test_vector_extractor.py](test_vector_extractor.py) | 5 | 3 format vector, schema, lỗi đọc; `test_data/` |
| [test_raster_extractor.py](test_raster_extractor.py) | 6 | CRS, extent, min/max DEM, lỗi đọc; `test_data/` |
| [test_batch_processor.py](test_batch_processor.py) | 7 | Normalizer, batch, JSON CLI; `batch_test_data/` |
| [test_vector_quality_checker.py](test_vector_quality_checker.py) | 10 | R01/RV01–RV06, apply/save; `qa_vector_data/` |
| [test_raster_quality_and_report.py](test_raster_quality_and_report.py) | 13 | 9 raster QA + 4 HTML/CLI; `qa_raster_data/`, `batch_test_data/` |

`expected/` chứa JSON tham khảo, nhưng test hiện chủ yếu assert trực tiếp giá trị; không tự động nạp hết các file expected. `output/` là kết quả đã lưu, không phải kết quả lần chạy mới. Một số test skip khi thiếu fixture; phải đọc tổng kết test.

## Script hỗ trợ: đầu vào và tác động

| Script | Tác động chính |
| --- | --- |
| `create_qa_vector_samples.py`, `create_qa_raster_samples.py` | Ghi lại `qa_vector_data/`, `qa_raster_data/`; chạy ngay khi import |
| `create_error_cases_vector.py`, `create_error_cases_raster_and_system.py` | Tạo/ghi đè `data/03_error_cases/`, gồm lỗi cố ý |
| `create_realistic_points.py` | Đọc DEM + GPKG, cập nhật dữ liệu điểm trong bộ realistic |
| `evaluate_error_cases.py` | Đọc CSV đáp án + `data/04_expected_results/error_cases_batch.json`, ghi `qa_evaluation_summary.md`; không chạy pipeline |
| `generate_benchmark_datasets.py` | Xóa/tạo lại các lô trong `benchmark_workspace/`, ghi manifest |
| `capture_env_info.py`, `run_benchmark.py` | Ghi thông tin môi trường / kết quả đo vào `data/05_benchmark_results/`; benchmark chạy mỗi kịch bản 3 lượt |
| `generate_compatibility_table.py` | Đọc `public_t3_batch.json` đã lưu, ghi bảng tương thích |
| `crosscheck_vector.py`, `crosscheck_raster.py` | Gọi `ogrinfo`/`gdalinfo`, đọc JSON tool đã lưu, ghi log/CSV/Markdown vào `data/06_crosscheck_results/` |

## Tái lập đúng kết quả đánh giá

- Chạy CLI/batch trên `data/03_error_cases` để có JSON mới **trước** khi chấm. Evaluator mặc định đọc đường dẫn cố định, có thể chấm snapshot cũ.
- Nếu không cập nhật baseline: gọi `BatchMetadataProcessor(...).save_to_json(temp_path)`, nạp evaluator bằng `importlib.util.spec_from_file_location`/`module_from_spec`/`exec_module`, gán `ACTUAL_JSON` và `SUMMARY_MD` trên module sang thư mục tạm rồi gọi `module.evaluate()`.
- Đợt review đã dùng cách lưu tạm này. Chỉ số crash isolation trong evaluator hiện ghi cứng; xem mục CR-07 trong [review](../docs/CODE_REVIEW.md).
- Chưa chạy lại benchmark và crosscheck; nguồn Tầng 3 `data/ha_tu_gis_pilot_v1/` đang thiếu. Không chạy generator để thay thế bằng dữ liệu khác rồi coi là tái lập.
- Các ca biên đã tái hiện ngoài 41 test nằm trong [review](../docs/CODE_REVIEW.md); cần regression test khi sửa lỗi tương ứng.
