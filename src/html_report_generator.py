"""Tương thích đường dẫn cũ; implementation ở src.reports.html."""

if __name__ == "__main__":
    import runpy
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    runpy.run_module("src.reports.html", run_name="__main__")
else:
    from src.reports.html import HtmlReportGenerator

    __all__ = ["HtmlReportGenerator"]
