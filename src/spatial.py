"""Tính thông số không gian dùng chung, không phụ thuộc GDAL."""

from collections.abc import Sequence
from math import hypot


def crs_details(srs) -> dict:
    """Đọc CRS từ đối tượng spatial reference của OGR/GDAL; thiếu giữ None."""
    if not srs:
        return {
            "crs_name": None,
            "epsg_code": None,
            "wkt": None,
            "is_projected": False,
            "units": None,
        }
    auth_name = srs.GetAuthorityName(None)
    auth_code = srs.GetAuthorityCode(None)
    projected = srs.IsProjected() == 1
    return {
        "crs_name": srs.GetName(),
        "epsg_code": f"{auth_name}:{auth_code}" if auth_name and auth_code else None,
        "wkt": srs.ExportToWkt(),
        "is_projected": projected,
        "units": srs.GetLinearUnitsName() if projected else srs.GetAngularUnitsName(),
    }


def pixel_size(transform: Sequence[float]) -> list[float]:
    """Độ dài hai vector pixel, kể cả affine có xoay hoặc xiên."""
    return [hypot(transform[1], transform[4]), hypot(transform[2], transform[5])]


def raster_bounds(transform: Sequence[float], width: int, height: int) -> dict[str, float]:
    """Bao cả bốn góc ngoài ảnh; chỉ làm tròn sau khi tính affine."""
    corners = [
        (
            transform[0] + col * transform[1] + row * transform[2],
            transform[3] + col * transform[4] + row * transform[5],
        )
        for col, row in [(0, 0), (width, 0), (0, height), (width, height)]
    ]
    xs, ys = zip(*corners)
    return dict(
        zip(
            ("xmin", "ymin", "xmax", "ymax"),
            [round(min(xs), 4), round(min(ys), 4), round(max(xs), 4), round(max(ys), 4)],
        )
    )
