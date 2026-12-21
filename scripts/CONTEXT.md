# Context script thực nghiệm

Cập nhật 2026-12-21. 12 script chuyển từ `tests/` sang `scripts/`, giữ tên file và đường dẫn dữ liệu đầu vào/đầu ra. Chạy từ gốc repository; 12 đường dẫn cũ `tests/<script>.py` vẫn chạy qua adapter dùng [loader chung](_compat.py). Loader giữ argv và namespace để các biến đường dẫn có thể cấu hình như trước.

| Nhóm | Script | Tác động |
| --- | --- | --- |
| Kiểm tra phát triển | [check.py](check.py) | Preflight runtime/công cụ, lint/format check, unit test; không sinh fixture; xem [DEVELOPMENT.md](../docs/DEVELOPMENT.md) |
| Fixture QA | [create_qa_vector_samples.py](create_qa_vector_samples.py), [create_qa_raster_samples.py](create_qa_raster_samples.py) | Ghi lại `tests/qa_vector_data/`, `tests/qa_raster_data/`; chỉ sinh khi gọi CLI/`main()` |
| 21 ca lỗi | [create_error_cases_vector.py](create_error_cases_vector.py), [create_error_cases_raster_and_system.py](create_error_cases_raster_and_system.py) | Tạo/ghi đè `data/03_error_cases/`, gồm lỗi cố ý |
| Realistic | [create_realistic_points.py](create_realistic_points.py) | Đọc DEM + GPKG, cập nhật dữ liệu điểm bộ realistic |
| Chấm QA | [evaluate_error_cases.py](evaluate_error_cases.py) | Đọc CSV đáp án + JSON đã có, ghi `data/04_expected_results/qa_evaluation_summary.md` |
| Benchmark | [generate_benchmark_datasets.py](generate_benchmark_datasets.py) | Xóa/tạo lại các lô trong `benchmark_workspace/`, ghi manifest |
| Benchmark | [capture_env_info.py](capture_env_info.py), [run_benchmark.py](run_benchmark.py) | Ghi môi trường/kết quả vào `data/05_benchmark_results/`; mỗi kịch bản chạy 3 lượt |
| Tầng 3 | [generate_compatibility_table.py](generate_compatibility_table.py) | Đọc `public_t3_batch.json` đã lưu, ghi bảng tương thích |
| Crosscheck | [crosscheck_vector.py](crosscheck_vector.py), [crosscheck_raster.py](crosscheck_raster.py) | Gọi ogrinfo/gdalinfo, đọc tool JSON, ghi log/CSV/Markdown tại `data/06_crosscheck_results/` |

Bốn generator QA/error-case không tạo file hay thư mục khi import. Hàm helper và biến cấu hình cũ giữ nguyên; QA thêm `main()`. Gọi helper/builder hoặc CLI vẫn sinh/ghi đè dữ liệu theo đường dẫn cấu hình.

## Lệnh và điều kiện chạy

```powershell
python -B -X utf8 scripts/evaluate_error_cases.py
python -B -X utf8 scripts/generate_benchmark_datasets.py
python -B -X utf8 scripts/run_benchmark.py
python -B -X utf8 scripts/crosscheck_vector.py
python -B -X utf8 scripts/crosscheck_raster.py
```

Đây là các lệnh độc lập theo tác vụ, không chạy cả danh sách như một suite mặc định. Evaluator cần JSON pipeline vừa tạo; các lệnh dùng đường dẫn mặc định sẽ ghi lại báo cáo đã lưu. Chạy tạm và môi trường QGIS: [tests/CONTEXT.md](../tests/CONTEXT.md).

## Giới hạn cần nhớ

- `evaluate_error_cases.py` không chạy pipeline, chỉ chấm JSON; độ phủ và MISSING tính từ số ca có kết quả, crash isolation ghi chưa đo (CR-07 đã sửa trong [review](../docs/CODE_REVIEW.md)).
- `run_benchmark.py --worker` dùng chính đường dẫn script hiện tại khi sinh tiến trình con; test entrypoint xác minh worker chạy được sau khi chuyển thư mục, không phải đo benchmark đầy đủ.
- Đã chạy benchmark 4 kịch bản × 3 lượt, sửa phép đo RAM Windows; crosscheck V1–V3/R1–R2 khớp 54/54 tiêu chí. Nguồn Tầng 3 vẫn thiếu; xem [VALIDATION.md](../docs/VALIDATION.md) để phân biệt kiểm chứng vận hành với baseline hiệu năng.
- Không chạy generator để lấp dữ liệu thiếu bằng dữ liệu khác; nguồn và bằng chứng nằm trong [data/CONTEXT.md](../data/CONTEXT.md).

Crosscheck raster tính resolution từ hai vector affine đầy đủ, extent từ bốn góc; tham chiếu độc lập helper src. Hai phía thiếu affine là khớp metadata thiếu, không chứng minh georeference hợp lệ. Scalar resolution cũ chỉ khớp pixel vuông; báo cáo ghi đúng mẫu/log đã dùng.

Benchmark giữ khóa/cột `crash_isolation_pct`, nhưng giá trị là độ phủ tệp có record thấp nhất qua các lượt; mẫu số từ tệp GIS liệt kê độc lập. Worker lỗi vẫn dừng phép đo; manifest rỗng/sai số tệp, bộ đếm sai hoặc đầu vào thay đổi đều bị từ chối. Đầu ra từng worker được tạo mới rồi mới chuyển về tên cũ; nhãn cache cũ chỉ biểu thị thứ tự lượt. Chi tiết tại [VALIDATION.md](../docs/VALIDATION.md).
