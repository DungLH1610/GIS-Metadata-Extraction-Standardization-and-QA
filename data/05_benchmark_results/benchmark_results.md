# Kết quả Đo Hiệu năng Pipeline (Benchmark — Tuần 10)

## 1. Môi trường thực nghiệm
- **Thời gian đo:** 2026-12-15T12:00:11
- **Hệ điều hành:** Windows 10 (10.0.26300)
- **CPU:** AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD (12 luồng)
- **RAM hệ thống:** 7.36 GB
- **Python / GDAL:** Python 3.11.18 | GDAL 3.12.4
- **Quy cách đo:** 3 lần lặp/mức tải trong tiến trình độc lập (Lần 1: cold/first-run; Lần 2–3: warm-cache); đo trọn luồng Batch → QA → JSON → HTML.

## 2. Bảng tổng hợp hiệu năng theo mức tải
| Kịch bản | Số tệp GIS | Dung lượng (MB) | Tổng bản ghi | Bản ghi lỗi | Trung vị (s) | Khoảng [Min – Max] (s) | Thông lượng (tệp/s) | Peak RAM (MB) | Cô lập lỗi |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `batch_10` | 10 | 0.61 | 25 | 1 | **0.129** | 0.116 – 0.319 | 77.58 | N/A | 100% |
| `batch_100` | 100 | 5.13 | 220 | 4 | **0.645** | 0.595 – 0.849 | 155.13 | N/A | 100% |
| `batch_500` | 500 | 25.45 | 1095 | 20 | **3.330** | 3.263 – 4.510 | 150.16 | N/A | 100% |
| `real_dem_single` | 1 | 13.15 | 1 | 0 | **0.172** | 0.167 – 0.202 | 5.82 | N/A | 100% |
