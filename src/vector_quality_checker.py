"""Tương thích đường dẫn cũ; implementation ở src.quality.vector."""

if __name__ == "__main__":
    import runpy
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    runpy.run_module("src.quality.vector", run_name="__main__")
else:
    from src.quality.vector import VectorQualityChecker

    __all__ = ["VectorQualityChecker"]
