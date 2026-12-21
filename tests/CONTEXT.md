# Context kiểm thử và môi trường

Xác minh ngày 2026-12-21 tại gốc repository. Sau tổ chức lại code: **90 test PASS, 0 skip** (41 test nghiệp vụ cũ + 7 test tương thích/entrypoint + 10 test hồi quy + 4 test hợp đồng pipeline + 3 test generator + 3 test runner + 6 test schema + 10 test đo lường + 6 test raster theo khối). Bộ 21 ca lỗi chạy mới khớp **21/21**, TP=23, FP=0, TN=2, FN=0.

## Chạy test

Lệnh chung: `python -B -X utf8 scripts/check.py --strict-runtime`; xem [DEVELOPMENT.md](../docs/DEVELOPMENT.md) để cài công cụ local. Runner kiểm tra môi trường/lint/format trước test và trả lỗi khi suite rỗng hoặc có skip. `--stage tests` chỉ chạy phần test sau preflight. Các lệnh unittest bên dưới vẫn được giữ.

Lint/format dùng [pyproject.toml](../pyproject.toml), công cụ ghim tại [requirements-dev.txt](../requirements-dev.txt). Có thể cài bằng Python GIS vào thư mục local không theo dõi Git: `python -m pip install --target .devtools -r requirements-dev.txt`. Trên Windows, chạy `.devtools/bin/ruff.exe check src scripts tests` và `.devtools/bin/ruff.exe format --check src scripts tests`; chỉ bỏ `--check` khi chủ động định dạng. Lượt H011: 22 lỗi lint đã sửa, 55 file đúng format, 63/63 test PASS. Kết quả hiện tại nằm ở đầu tài liệu.

Nếu Python trên PATH đã có `osgeo` và `numpy`:

```powershell
python -B -X utf8 -m unittest discover -s tests -v
python -B -X utf8 -m unittest discover -s tests -p "test_vector_quality_checker.py" -v
```

Trên máy đã rà soát, `python`/`conda` không có trên PATH và chưa tìm thấy `gis_env`. Runtime QGIS sau đã chạy thành công:

```powershell
& (Get-Command python-qgis-ltr.bat -ErrorAction Stop).Source -B -X utf8 -m unittest discover -s tests -v
```

Python **3.12.16**, GDAL **3.13.3**, NumPy **2.5.4** là phiên bản trả về từ runtime này. Đường dẫn phụ thuộc máy; kiểm tra tồn tại trước khi dùng. Miniconda base trên máy là Python 3.9.12, không có `osgeo`/NumPy, không dùng để kết luận code GIS bị lỗi. Đã có [environment.yml](../environment.yml) và [runtime.json](../runtime.json); Conda mới đã đạt 90/90 test, 0 skip với cùng phiên bản; [lockfile Windows 64-bit](../environment.win-64.lock) ghi 71 gói đã cài. H023 tái tạo prefix mới trực tiếp từ lockfile, offline từ cache local: 71/71 gói khớp, runner strict 90/90 PASS, 0 skip; [bằng chứng](../docs/validation/2026-12-21-lock.json).

## Chọn test theo thay đổi

| File | Số test | Phạm vi / fixture |
| --- | ---: | --- |
| [test_vector_extractor.py](test_vector_extractor.py) | 5 | 3 format vector, schema, lỗi đọc; `test_data/` |
| [test_raster_extractor.py](test_raster_extractor.py) | 6 | CRS, extent, min/max DEM, lỗi đọc; `test_data/` |
| [test_batch_processor.py](test_batch_processor.py) | 7 | Normalizer, batch, JSON CLI; `batch_test_data/` |
| [test_vector_quality_checker.py](test_vector_quality_checker.py) | 10 | R01/RV01–RV06, apply/save; `qa_vector_data/` |
| [test_raster_quality_and_report.py](test_raster_quality_and_report.py) | 13 | 9 raster QA + 4 HTML/CLI; `qa_raster_data/`, `batch_test_data/` |
| [test_entrypoints.py](test_entrypoints.py) | 7 | Import cũ/mới, hai lệnh CLI, exit code, benchmark worker cũ/mới, tham số CLI và cấu hình evaluator cũ; dữ liệu tạm |
| [test_regressions.py](test_regressions.py) | 10 | CR-01–CR-07, dữ liệu tạm và fault injection |
| [test_pipeline_contract.py](test_pipeline_contract.py) | 4 | Schema lỗi, dict độc lập, lỗi giữa các layer, tùy chỉnh hằng class; dữ liệu tạm |
| [test_generators.py](test_generators.py) | 3 | Import không ghi file; CLI cũ/mới; helper và biến cấu hình cũ; dữ liệu tạm |
| [test_checks.py](test_checks.py) | 3 | Lỗi môi trường, strict runtime, suite rỗng/skip/fail |
| [test_raster_windows.py](test_raster_windows.py) | 6 | Cửa sổ có giới hạn, biên ảnh, NoData/NaN, cực trị toàn ảnh, lỗi đọc giữa chừng, GeoTIFF tiled/striped và band 1 |
| [test_measurement.py](test_measurement.py) | 10 | Affine/gdalinfo, độ phủ benchmark, worker cũ/mới, output cũ và lỗi đo lường |
| [test_schema.py](test_schema.py) | 6 | Schema offline, ba dạng record, batch và lỗi cấu trúc |

`expected/` chứa JSON tham khảo, nhưng test hiện chủ yếu assert trực tiếp giá trị; không tự động nạp hết các file expected. `output/` là kết quả đã lưu, không phải kết quả lần chạy mới. Một số test skip khi thiếu fixture; phải đọc tổng kết test.

## Script hỗ trợ

12 script thực nghiệm đã chuyển từ `tests/` sang `scripts/`. Lệnh mới, đầu vào/đầu ra và tác động ghi dữ liệu nằm tại [scripts/CONTEXT.md](../scripts/CONTEXT.md). `tests/` giữ unit test, fixture và 12 adapter cho script cũ; cache Python không còn được Git theo dõi.

## Tái lập đúng kết quả đánh giá

- Chạy CLI/batch trên `data/03_error_cases` để có JSON mới **trước** khi chấm. Evaluator mặc định đọc đường dẫn cố định, có thể chấm snapshot cũ.
- Nếu không cập nhật baseline: gọi `BatchMetadataProcessor(...).save_to_json(temp_path)`, nạp `scripts/evaluate_error_cases.py` bằng `importlib.util.spec_from_file_location`/`module_from_spec`/`exec_module`, gán `ACTUAL_JSON` và `SUMMARY_MD` trên module sang thư mục tạm rồi gọi `module.evaluate()`.
- Đợt review đã dùng cách lưu tạm này. Evaluator tính độ phủ và MISSING, không kết luận crash isolation chỉ từ JSON; xem mục CR-07 trong [review](../docs/CODE_REVIEW.md).
- Đã kiểm chứng benchmark và crosscheck các mẫu hiện có; phạm vi/giới hạn tại [VALIDATION.md](../docs/VALIDATION.md). Nguồn Tầng 3 `data/ha_tu_gis_pilot_v1/` đang thiếu. Không chạy generator để thay thế bằng dữ liệu khác rồi coi là tái lập.
- 10 test hồi quy trong [test_regressions.py](test_regressions.py) kiểm tra CR-01–CR-07 bằng dữ liệu tạm, gồm cận ngưỡng NoData, affine xoay và lỗi QA sau extract.

Hợp đồng JSON: [SCHEMA.md](../docs/SCHEMA.md), 6 test trong [test_schema.py](test_schema.py) kiểm tra record thô/chuẩn hóa/lỗi batch, schema và đầu ra thực trong thư mục tạm.
