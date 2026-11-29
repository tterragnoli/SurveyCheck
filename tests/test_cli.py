import pytest
from pyogrio.errors import DataSourceError

from totalstation_gpkg.cli import format_validation_report
import totalstation_gpkg.cli as cli
from totalstation_gpkg.validation import (
    AnomalousHeight,
    DuplicateID,
    InvalidNumber,
    MissingValue,
    ValidationReport,
)


def test_format_validation_report_includes_all_findings():
    report = ValidationReport(
        duplicate_ids=(DuplicateID("A", (2, 5)),),
        missing_values=(MissingValue(3, "z"),),
        invalid_numbers=(InvalidNumber(4, "x"),),
        anomalous_heights=(AnomalousHeight(5, "A", "MANHOLE", 12.5, 4.25),),
    )

    text = format_validation_report(report)

    assert "Validation report:" in text
    assert "Duplicate ID 'A': rows 2, 5" in text
    assert "Missing value: row 3, field z" in text
    assert "Invalid number: row 4, field x" in text
    assert "Z=12.5 (z-MAD=4.25)" in text


def test_format_validation_report_describes_empty_report():
    report = ValidationReport((), (), (), ())

    text = format_validation_report(report)

    assert "No duplicate IDs." in text
    assert "No missing values." in text
    assert "No invalid numeric values." in text
    assert "No anomalous elevations." in text


def test_cli_reports_pyogrio_export_errors(monkeypatch, capsys, tmp_path):
    report = ValidationReport((), (), (), ())
    monkeypatch.setattr(cli, "read_points", lambda _path: [])
    monkeypatch.setattr(cli, "validate_points", lambda _records: report)
    monkeypatch.setattr(cli, "export_geopackage", _fail_export)

    with pytest.raises(SystemExit) as exc_info:
        cli.main(
            [
                str(tmp_path / "input.csv"),
                str(tmp_path / "output.gpkg"),
                "--crs",
                "EPSG:32632",
            ]
        )

    assert exc_info.value.code == 2
    assert "Error writing GeoPackage: driver could not create the file" in (
        capsys.readouterr().err
    )


def _fail_export(*_args):
    raise DataSourceError("driver could not create the file")
