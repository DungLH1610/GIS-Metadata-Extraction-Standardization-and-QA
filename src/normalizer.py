import copy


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

    @classmethod
    def normalize(cls, record: dict, data_type: str = "unknown") -> dict:
        """Nhận 1 bản ghi metadata thô và trả về bản ghi đã chuẩn hóa."""
        norm = copy.deepcopy(record)

        # 1. Chuẩn hóa khối identification
        ident = norm.get("identification", {})
        ident["data_type"] = data_type

        raw_format = ident.get("file_format")
        if raw_format in cls.FORMAT_MAP:
            ident["file_format"] = cls.FORMAT_MAP[raw_format]

        file_path = ident.get("file_path")
        if isinstance(file_path, str):
            ident["file_path"] = file_path.replace("\\", "/")

        # 2. Chuẩn hóa đơn vị đo trong spatial_reference
        srs = norm.get("spatial_reference", {})
        raw_unit = srs.get("units")
        if isinstance(raw_unit, str):
            srs["units"] = cls.UNIT_MAP.get(raw_unit.strip().lower(), raw_unit)

        # 3. Chuẩn hóa tên kiểu hình học trong schema (Vector)
        schema = norm.get("schema", {})
        raw_geom = schema.get("geometry_type")
        if isinstance(raw_geom, str):
            schema["geometry_type"] = cls.GEOMETRY_MAP.get(raw_geom, raw_geom)

        return norm