from totalstation_gpkg.csv_reader import PointRecord
from totalstation_gpkg.validation import validate_points


def _record(line_number, point_id, z, code="MANHOLE"):
    return PointRecord(
        line_number=line_number,
        point_id=point_id,
        x=float(line_number),
        y=float(line_number),
        z=z,
        code=code,
        missing_fields=(),
        invalid_numeric_fields=(),
    )


def test_validation_finds_duplicate_ids_and_per_code_height_outlier():
    records = [
        _record(2, "A", 10.0),
        _record(3, "B", 10.1),
        _record(4, "C", 9.9),
        _record(5, "D", 10.0),
        _record(6, "A", 100.0),
        _record(7, "E", 50.0, code="TREE"),
    ]

    report = validate_points(records)

    assert report["duplicates"] == ["  Duplicate ID 'A': rows 2, 6"]
    assert report["anomalies"][0].startswith(
        "  Anomalous elevation: row 6, ID 'A', code 'MANHOLE', Z=100 (z-MAD="
    )


def test_validation_skips_codes_with_fewer_than_five_valid_heights():
    report = validate_points(
        [_record(2, "A", 1.0), _record(3, "B", 100.0), _record(4, "C", 1.0)]
    )

    assert report["anomalies"] == ["  No anomalous elevations."]


def test_validation_flags_values_different_from_median_when_mad_is_zero():
    records = [
        _record(2, "A", 10.0),
        _record(3, "B", 10.0),
        _record(4, "C", 10.0),
        _record(5, "D", 10.0),
        _record(6, "E", 12.0),
    ]

    report = validate_points(records)

    assert report["anomalies"] == [
        "  Anomalous elevation: row 6, ID 'E', code 'MANHOLE', "
        "Z=12 (MAD is zero)"
    ]


def test_validation_tolerance_ignores_close_elevations_with_nonzero_mad():
    records = [
        _record(2, "A", 9.9),
        _record(3, "B", 10.0),
        _record(4, "C", 10.0),
        _record(5, "D", 10.02),
        _record(6, "E", 12.0),
    ]

    report = validate_points(records)

    assert report["anomalies"][0].startswith(
        "  Anomalous elevation: row 6, ID 'E', code 'MANHOLE', Z=12 (z-MAD="
    )


def test_validation_tolerance_ignores_close_elevations_when_mad_is_zero():
    records = [
        _record(2, "A", 10.0),
        _record(3, "B", 10.0),
        _record(4, "C", 10.0),
        _record(5, "D", 10.0),
        _record(6, "E", 10.02),
    ]

    report = validate_points(records)

    assert report["anomalies"] == ["  No anomalous elevations."]


def test_validation_ignores_exact_tolerance_with_floating_point_rounding():
    records = [
        _record(2, "A", 150.0),
        _record(3, "B", 150.0),
        _record(4, "C", 150.0),
        _record(5, "D", 150.0),
        _record(6, "E", 150.02),
    ]

    report = validate_points(records)

    assert report["anomalies"] == ["  No anomalous elevations."]


def test_validation_returns_ready_to_print_missing_and_invalid_messages():
    record = PointRecord(
        line_number=2,
        point_id="A",
        x=None,
        y=1.0,
        z=None,
        code=None,
        missing_fields=("x", "z", "codice"),
        invalid_numeric_fields=("y",),
    )

    report = validate_points([record])

    assert report["duplicates"] == ["  No duplicate IDs."]
    assert report["missing"] == [
        "  Missing value: row 2, field x",
        "  Missing value: row 2, field z",
        "  Missing value: row 2, field codice",
    ]
    assert report["invalid"] == ["  Invalid number: row 2, field y"]
    assert report["anomalies"] == ["  No anomalous elevations."]
