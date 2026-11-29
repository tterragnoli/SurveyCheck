"""Command-line interface for processing total station survey data."""

import argparse
from pathlib import Path
from typing import Sequence

from pyogrio.errors import DataLayerError, DataSourceError
from pyproj import CRS
from pyproj.exceptions import CRSError

from totalstation_gpkg.csv_reader import read_points
from totalstation_gpkg.geopackage import export_geopackage
from totalstation_gpkg.validation import validate_points


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a total station CSV and export a GeoPackage."
    )
    parser.add_argument("input_csv", type=Path, help="Input points CSV file")
    parser.add_argument("output_gpkg", type=Path, help="GeoPackage output file")
    parser.add_argument(
        "--crs",
        required=True,
        help="Coordinate reference system, for example EPSG:32632",
    )
    return parser


def format_validation_report(report: dict[str, list[str]]) -> str:
    """Return a human-readable validation report."""
    messages = ["Validation report:"]
    messages.extend(report["duplicates"])
    messages.extend(report["missing"])
    messages.extend(report["invalid"])
    messages.extend(report["anomalies"])
    return "\n".join(messages)


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        CRS.from_user_input(args.crs)
        records = read_points(args.input_csv)
        report = validate_points(records)
        print(format_validation_report(report))
        exported = export_geopackage(records, args.output_gpkg, args.crs)
    except (DataLayerError, DataSourceError) as error:
        parser.error(f"Error writing GeoPackage: {error}")
    except (CRSError, OSError, ValueError) as error:
        parser.error(str(error))

    excluded = len(records) - exported
    print(f"Exported {exported} points to {args.output_gpkg}.")
    if excluded:
        print(f"Excluded {excluded} records without valid X and Y coordinates.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
