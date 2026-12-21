import csv
import json
import os

EXPECTED_CSV = "data/04_expected_results/expected_qa_findings.csv"
ACTUAL_JSON = "data/04_expected_results/error_cases_batch.json"
SUMMARY_MD = "data/04_expected_results/qa_evaluation_summary.md"


def parse_expected_rules(raw: str) -> set[str]:
    if not raw or not raw.strip():
        return set()
    return {r.strip() for r in raw.split("|") if r.strip()}


def get_actual_status(checks: list[dict]) -> str:
    statuses = {c.get("status") for c in checks}
    if "ERROR" in statuses:
        return "ERROR"
    if "WARNING" in statuses:
        return "WARNING"
    if "UNSUPPORTED" in statuses:
        return "UNSUPPORTED"
    return "PASS"


def evaluate() -> None:
    if not os.path.isfile(EXPECTED_CSV):
        raise FileNotFoundError(f"Không tìm thấy bảng đáp án: {EXPECTED_CSV}")
    if not os.path.isfile(ACTUAL_JSON):
        raise FileNotFoundError(f"Không tìm thấy kết quả JSON: {ACTUAL_JSON}")

    with open(ACTUAL_JSON, "r", encoding="utf-8") as f:
        batch_report = json.load(f)

    datasets = batch_report.get("datasets", [])
    unsupported = batch_report.get("batch_summary", {}).get("unsupported_files", [])

    # Gom toàn bộ bản ghi theo đường dẫn chuẩn hóa (vì 1 tệp GPKG có thể có nhiều layer)
    records_by_rel = {}
    for rec in datasets:
        fpath = rec.get("identification", {}).get("file_path", "").replace("\\", "/")
        records_by_rel.setdefault(fpath, []).append(rec)

    rows_report = []
    tp = fp = tn = fn = 0
    exact_case_matches = 0
    total_cases = 0
    missing_cases = 0

    with open(EXPECTED_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_cases += 1
            cid = row["case_id"]
            rel_path = row["relative_path"].replace("\\", "/")
            expected_status = row["expected_status"].strip()
            expected_rules = parse_expected_rules(row["expected_rules"])

            # Tìm bản ghi khớp đuôi đường dẫn
            matched_records = [
                rec
                for full_p, recs in records_by_rel.items()
                if full_p.endswith(rel_path)
                for rec in recs
            ]

            if any(p.replace("\\", "/").endswith(rel_path) for p in unsupported):
                actual_status = "UNSUPPORTED"
                actual_rules = {"B02"}
            elif matched_records:
                all_checks = []
                for rec in matched_records:
                    all_checks.extend(rec.get("quality", {}).get("checks", []))
                actual_status = get_actual_status(all_checks)
                actual_rules = {c.get("rule_id") for c in all_checks if c.get("rule_id")}
            else:
                actual_status = "MISSING"
                actual_rules = set()
                missing_cases += 1

            # Tính TP / FP / TN / FN theo luật QA
            if actual_status != "MISSING" and not expected_rules and not actual_rules:
                tn += 1
            else:
                tp += len(expected_rules & actual_rules)
                fn += len(expected_rules - actual_rules)
                fp += len(actual_rules - expected_rules)

            is_match = (actual_status == expected_status) and (actual_rules == expected_rules)
            if is_match:
                exact_case_matches += 1

            rows_report.append(
                {
                    "case_id": cid,
                    "rel_path": rel_path,
                    "expected_status": expected_status,
                    "actual_status": actual_status,
                    "expected_rules": ", ".join(sorted(expected_rules)) or "—",
                    "actual_rules": ", ".join(sorted(actual_rules)) or "—",
                    "match": "KHỚP" if is_match else "LỆCH",
                }
            )

    precision = (tp / (tp + fp) * 100.0) if (tp + fp) > 0 else 100.0
    recall = (tp / (tp + fn) * 100.0) if (tp + fn) > 0 else 100.0
    covered_cases = total_cases - missing_cases
    coverage = (covered_cases / total_cases * 100.0) if total_cases else 0.0

    # In bảng tóm tắt ra màn hình Terminal
    print(f"=== KẾT QUẢ ĐỐI CHIẾU TỰ ĐỘNG {total_cases} CA KIỂM THỬ LỖI (TUẦN 8) ===")
    for r in rows_report:
        print(
            f"[{r['match']:4}] {r['case_id']} | {r['rel_path']:40} | "
            f"Exp: {r['expected_status']:11} ({r['expected_rules']}) -> "
            f"Act: {r['actual_status']:11} ({r['actual_rules']})"
        )

    print("\n--- CHỈ SỐ ĐỊNH LƯỢNG ---")
    print(f"Tổng số ca khớp hoàn toàn : {exact_case_matches}/{total_cases}")
    print(
        f"Số ca có kết quả         : {covered_cases}/{total_cases} ({coverage:.2f}%) | MISSING = {missing_cases}"
    )
    print(f"TP = {tp} | FP = {fp} | TN = {tn} | FN = {fn}")
    print(f"Precision (Độ chính xác)  : {precision:.2f}% (Mục tiêu >= 90%)")
    print(f"Recall (Độ nhạy)          : {recall:.2f}% (Mục tiêu >= 90%)")

    # Xuất bảng kết quả ra tệp Markdown để đưa vào luận văn
    lines = [
        "# Kết quả Đánh giá Tự động Bộ ca Kiểm thử Lỗi (Tuần 8)\n",
        f"- **Tổng số ca kiểm thử:** {total_cases}",
        f"- **Số ca khớp hoàn toàn (Status + Rules):** {exact_case_matches}/{total_cases}",
        f"- **Chỉ số phát hiện lỗi (Micro-average):** TP = {tp}, FP = {fp}, TN = {tn}, FN = {fn}",
        f"- **Độ chính xác (Precision):** **{precision:.2f}%** (Ngưỡng mục tiêu: $\\ge 90\\%$)",
        f"- **Độ nhạy (Recall):** **{recall:.2f}%** (Ngưỡng mục tiêu: $\\ge 90\\%$)",
        f"- **Số ca có kết quả:** {covered_cases}/{total_cases} ({coverage:.2f}%); MISSING = {missing_cases}",
        "- **Cô lập lỗi (Crash Isolation):** chưa đo; JSON đã lưu chỉ chứng minh độ phủ kết quả, không chứng minh tiến trình chạy không bị sập.\n",
        "| Mã ca | Tệp kiểm thử | Trạng thái kỳ vọng | Trạng thái thực tế | Luật kỳ vọng | Luật thực tế | Kết quả |",
        "| :---: | --- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in rows_report:
        lines.append(
            f"| {r['case_id']} | `{r['rel_path']}` | {r['expected_status']} | "
            f"{r['actual_status']} | {r['expected_rules']} | {r['actual_rules']} | **{r['match']}** |"
        )

    with open(SUMMARY_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nĐã xuất báo cáo đánh giá Markdown ra: {SUMMARY_MD}")


if __name__ == "__main__":
    evaluate()
