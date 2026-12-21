import copy
import math


class MetadataNormalizer:
    """Chuẩn hóa metadata thô từ Vector và Raster về cùng một quy ước thống nhất."""

    FORMAT_MAP = {
        "GPKG": "GeoPackage",
        "ESRI Shapefile": "Shapefile",
        "SHP": "Shapefile",
        "GeoJSON": "GeoJSON",
        "GEOJSON": "GeoJSON",
        "GTiff": "GeoTIFF",
        "TIF": "GeoTIFF",
        "TIFF": "GeoTIFF",
    }

    UNIT_MAP = {
        "metre": "meters",
        "meter": "meters",
        "m": "meters",
        "degree": "degrees",
        "deg": "degrees",
    }

    GEOMETRY_MAP = {
        "Line String": "LineString",
        "Multi Point": "MultiPoint",
        "Multi Line String": "MultiLineString",
        "Multi Polygon": "MultiPolygon",
        "Geometry Collection": "GeometryCollection",
    }

    @staticmethod
    def _sanitize_number(value):
        """Chuyển NaN, Infinity hoặc giá trị khởi tạo DBL_MAX (~1e308) thành None."""
        if isinstance(value, float) and (not math.isfinite(value) or abs(value) >= 1e300):
            return None
        return value

    @classmethod
    def normalize(cls, record: dict, data_type: str = "unknown") -> dict:
        """Nhận 1 bản ghi metadata thô và trả về bản ghi đã chuẩn hóa an toàn."""
        if not isinstance(record, dict):
            raise ValueError("Bản ghi metadata đầu vào phải là kiểu dict.")

        norm = copy.deepcopy(record)

        # 1. Chuẩn hóa khối identification
        ident = norm.setdefault("identification", {})
        ident["data_type"] = data_type

        raw_format = ident.get("file_format")
        if raw_format in cls.FORMAT_MAP:
            ident["file_format"] = cls.FORMAT_MAP[raw_format]

        file_path = ident.get("file_path")
        if isinstance(file_path, str):
            ident["file_path"] = file_path.replace("\\", "/")

        # 2. Chuẩn hóa đơn vị đo trong spatial_reference
        srs = norm.setdefault("spatial_reference", {})
        raw_unit = srs.get("units")
        if isinstance(raw_unit, str):
            srs["units"] = cls.UNIT_MAP.get(raw_unit.strip().lower(), raw_unit)

        # 3. Chuẩn hóa tên kiểu hình học trong schema (Vector)
        schema = norm.setdefault("schema", {})
        raw_geom = schema.get("geometry_type")
        if isinstance(raw_geom, str):
            schema["geometry_type"] = cls.GEOMETRY_MAP.get(raw_geom, raw_geom)

        # 4. Làm sạch NaN / Infinity trong extent và statistics để đảm bảo JSON hợp lệ
        extent = norm.setdefault("extent", {})
        for key in ("xmin", "ymin", "xmax", "ymax"):
            if key in extent:
                extent[key] = cls._sanitize_number(extent[key])

        stats = norm.setdefault("statistics", {})
        for key in ("nodata_value", "min_value", "max_value"):
            if key in stats:
                stats[key] = cls._sanitize_number(stats[key])

        return norm
