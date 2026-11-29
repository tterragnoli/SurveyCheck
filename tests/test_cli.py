import pytest
from pyogrio.errors import DataSourceError

from totalstation_gpkg.cli import format_validation_report
import totalstation_gpkg.cli as cli


def test_format_validation_report_includes_all_findings():
    report = {
        "duplicates": ["  Duplicate ID 'A': rows 2, 5"],
        "missing": ["  Missing value: row 3, field z"],
        "invalid": ["  Invalid number: row 4, field x"],
        "anomalies": [
            "  Anomalous elevation: row 5, ID 'A', code 'MANHOLE', "
            "Z=12.5 (z-MAD=4.25)"
        ],
    }

    text = format_validation_report(report)

    assert text == (
        "Validation report:\n"
        "  Duplicate ID 'A': rows 2, 5\n"
        "  Missing value: row 3, field z\n"
        "  Invalid number: row 4, field x\n"
        "  Anomalous elevation: row 5, ID 'A', code 'MANHOLE', Z=12.5 (z-MAD=4.25)"
    )


def test_format_validation_report_describes_empty_report():
    report = {
        "duplicates": ["  No duplicate IDs."],
        "missing": ["  No missing values."],
        "invalid": ["  No invalid numeric values."],
        "anomalies": ["  No anomalous elevations."],
    }

    text = format_validation_report(report)

    assert text == (
        "Validation report:\n"
        "  No duplicate IDs.\n"
        "  No missing values.\n"
        "  No invalid numeric values.\n"
        "  No anomalous elevations."
    )


def test_cli_reports_pyogrio_export_errors(monkeypatch, capsys, tmp_path):
    report = {
        "duplicates": ["  No duplicate IDs."],
        "missing": ["  No missing values."],
        "invalid": ["  No invalid numeric values."],
        "anomalies": ["  No anomalous elevations."],
    }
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
