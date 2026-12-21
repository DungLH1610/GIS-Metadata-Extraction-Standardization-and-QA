"""Tương thích đường dẫn cũ; implementation ở src.extractors.vector."""

if __name__ == "__main__":
    import runpy
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    runpy.run_module("src.extractors.vector", run_name="__main__")
else:
    from src.extractors.vector import VectorMetadataExtractor

    __all__ = ["VectorMetadataExtractor"]
