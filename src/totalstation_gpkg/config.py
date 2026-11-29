"""Configuration settings for CSV validation and GeoPackage export."""

# Column names required in the input CSV header.
REQUIRED_COLUMNS = ("id", "x", "y", "z", "codice")

# Column names that must contain numeric values.
NUMERIC_COLUMNS = ("x", "y", "z")

# Absolute modified MAD score above which an elevation is anomalous.
MAD_THRESHOLD = 3.5

# Minimum number of valid elevations required to evaluate a code group.
MIN_GROUP_SIZE = 5

# GeoPackage layer name used for exported points.
LAYER_NAME = "points"

# Elevations within this many units of the group median are not anomalous.
HEIGHT_TOLERANCE = 0.02

# Group labels organize the GUI choices; only the CRS strings are selectable.
CRS_OPTIONS_BY_COUNTRY = {
    "Italy": (
        "EPSG:32632 - WGS 84 / UTM zone 32N",
        "EPSG:32633 - WGS 84 / UTM zone 33N",
        "EPSG:7791 - RDN2008 / UTM zone 32N",
        "EPSG:7792 - RDN2008 / UTM zone 33N",
        "EPSG:3003 - Monte Mario / Italy zone 1",
        "EPSG:3004 - Monte Mario / Italy zone 2",
    ),
    "Germany": (
        "EPSG:25832 - ETRS89 / UTM zone 32N",
        "EPSG:25833 - ETRS89 / UTM zone 33N",
        "EPSG:31466 - DHDN / 3-degree Gauss-Kruger zone 2",
        "EPSG:31467 - DHDN / 3-degree Gauss-Kruger zone 3",
        "EPSG:31468 - DHDN / 3-degree Gauss-Kruger zone 4",
        "EPSG:31469 - DHDN / 3-degree Gauss-Kruger zone 5",
    ),
    "United Kingdom": (
        "EPSG:27700 - OSGB36 / British National Grid (Great Britain)",
        "EPSG:29903 - TM75 / Irish Grid (Northern Ireland)",
    ),
}
