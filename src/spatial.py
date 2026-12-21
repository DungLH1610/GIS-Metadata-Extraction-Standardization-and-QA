"""Tính thông số không gian dùng chung, không phụ thuộc GDAL."""
from math import hypot


def pixel_size(transform) -> list[float]:
    """Độ dài hai vector pixel, kể cả affine có xoay hoặc xiên."""
    return [hypot(transform[1], transform[4]), hypot(transform[2], transform[5])]


def raster_bounds(transform, width: int, height: int) -> dict:
    """Bao cả bốn góc ngoài ảnh; chỉ làm tròn sau khi tính affine."""
    corners = [
        (transform[0] + col * transform[1] + row * transform[2],
         transform[3] + col * transform[4] + row * transform[5])
        for col, row in [(0, 0), (width, 0), (0, height), (width, height)]
    ]
    xs, ys = zip(*corners)
    return dict(zip(('xmin', 'ymin', 'xmax', 'ymax'),
                    [round(min(xs), 4), round(min(ys), 4),
                     round(max(xs), 4), round(max(ys), 4)]))
