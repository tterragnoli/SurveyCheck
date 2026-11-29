"""Interactive text menu for total station CSV validation and export."""

from pathlib import Path

from pyogrio.errors import DataLayerError, DataSourceError
from pyproj import CRS
from pyproj.exceptions import CRSError

from totalstation_gpkg.cli import format_validation_report
from totalstation_gpkg.csv_reader import CSVFormatError, read_points
from totalstation_gpkg.geopackage import export_geopackage
from totalstation_gpkg.validation import validate_points


def _clean_path(value: str) -> Path:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1]
    return Path(value)


def main() -> None:
    input_csv: Path | None = None
    crs: str | None = None

    while True:
        print()
        print(f"Input CSV: {input_csv if input_csv is not None else 'Not set'}")
        print(f"CRS: {crs if crs is not None else 'Not set'}")
        print()
        print("1. Choose the input CSV file")
        print("2. Set the CRS (for example EPSG:32632)")
        print("3. Check the data and show the validation report")
        print("4. Export to GeoPackage")
        print("5. Quit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            try:
                value = input("Input CSV path: ")
                candidate = _clean_path(value)
                if not candidate.exists():
                    print(f"Error: Input CSV file does not exist: {candidate}")
                elif candidate.is_dir():
                    print(f"Error: Input path is a folder, not a CSV file: {candidate}")
                else:
                    input_csv = candidate
                    print(f"Input CSV set to: {input_csv}")
            except (OSError, ValueError) as error:
                print(f"Error: {error}")
        elif choice == "2":
            value = input("CRS (for example EPSG:32632): ").strip()
            try:
                CRS.from_user_input(value)
                crs = value
                print(f"CRS set to: {crs}")
            except (CRSError, ValueError) as error:
                print(f"Error: {error}")
        elif choice == "3":
            if input_csv is None:
                print("Error: Choose an input CSV file first.")
                continue
            try:
                records = read_points(input_csv)
                report = validate_points(records)
                print(format_validation_report(report))
            except (CSVFormatError, OSError, ValueError) as error:
                print(f"Error: {error}")
        elif choice == "4":
            if input_csv is None:
                print("Error: Choose an input CSV file first.")
                continue
            if crs is None:
                print("Error: Set the CRS first.")
                continue
            try:
                output_value = input("Output GeoPackage path: ").strip()
                if not output_value:
                    raise ValueError("The output path cannot be empty.")
                output_path = _clean_path(output_value)
                if output_path.is_dir():
                    raise ValueError(
                        f"Output path is a folder, not a GeoPackage file: {output_path}"
                    )
                if output_path.suffix.lower() != ".gpkg":
                    output_path = output_path.with_suffix(".gpkg")
                if output_path.is_dir():
                    raise ValueError(
                        f"Output path is a folder, not a GeoPackage file: {output_path}"
                    )
                if output_path.exists():
                    confirmation = input(
                        f"{output_path} already exists. Overwrite? [y/N]: "
                    ).strip().lower()
                    if confirmation not in ("y", "yes"):
                        print("Export cancelled.")
                        continue

                CRS.from_user_input(crs)
                records = read_points(input_csv)
                report = validate_points(records)
                print(format_validation_report(report))
                exported = export_geopackage(records, output_path, crs)
                excluded = len(records) - exported
                print(f"Exported {exported} points to {output_path}.")
                if excluded:
                    print(
                        f"Excluded {excluded} records without valid X and Y coordinates."
                    )
            except (DataLayerError, DataSourceError) as error:
                print(f"Error writing GeoPackage: {error}")
            except (CSVFormatError, CRSError, OSError, ValueError) as error:
                print(f"Error: {error}")
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Error: Choose one of the menu options 1-5.")


if __name__ == "__main__":
    main()
