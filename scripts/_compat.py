"""Chuyển tiếp script cũ mà vẫn giữ argv và biến toàn cục của module gọi."""

from pathlib import Path


def run_legacy_script(filename: str, namespace: dict) -> None:
    """Nạp implementation cố định vào namespace của đường dẫn cũ.

    Giữ __name__/__file__ để main guard và benchmark worker hoạt động như cũ.
    Dùng cùng namespace để việc gán EXPECTED_CSV/ACTUAL_JSON/SUMMARY_MD của
    caller vẫn tác động tới các hàm đã nạp. Filename do adapter nội bộ cung cấp.
    """
    implementation = Path(__file__).resolve().parent / filename
    code = compile(implementation.read_bytes(), str(implementation), "exec")
    exec(code, namespace)
