"""Tkinter interface for total station CSV validation and export."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pyogrio.errors import DataLayerError, DataSourceError
from pyproj import CRS
from pyproj.exceptions import CRSError

from totalstation_gpkg.cli import format_validation_report
from totalstation_gpkg.config import CRS_OPTIONS_BY_COUNTRY
from totalstation_gpkg.csv_reader import PointRecord, read_points
from totalstation_gpkg.geopackage import export_geopackage
from totalstation_gpkg.validation import validate_points


def extract_crs_code(value: str) -> str:
    """Return the CRS code from a dropdown entry or typed value."""
    return value.split(" - ", 1)[0].strip()


class TotalStationGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Total Station CSV Validation")
        self.root.minsize(600, 400)
        self.csv_path: Path | None = None

        controls = ttk.Frame(root, padding=10)
        controls.pack(fill=tk.X)

        ttk.Button(
            controls, text="Choose CSV...", command=self._choose_csv
        ).grid(row=0, column=0, sticky=tk.W)
        self.path_label = ttk.Label(controls, text="No CSV selected")
        self.path_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(controls, text="CRS:").grid(
            row=1, column=0, sticky=tk.W, pady=(10, 0)
        )
        crs_options = []
        for country_options in CRS_OPTIONS_BY_COUNTRY.values():
            for option in country_options:
                crs_options.append(option)
        self.crs_entry = ttk.Combobox(
            controls,
            values=crs_options,
            state="normal",
        )
        self.crs_entry.set("")
        self.crs_entry.grid(row=1, column=1, sticky=tk.EW, pady=(10, 0))
        ttk.Label(controls, text="Choose or type a CRS code").grid(
            row=1, column=2, sticky=tk.W, padx=(8, 0), pady=(10, 0)
        )

        ttk.Button(
            controls, text="Check data", command=self._check_data
        ).grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        ttk.Button(
            controls,
            text="Export GeoPackage...",
            command=self._export_geopackage,
        ).grid(row=2, column=1, sticky=tk.W, pady=(10, 0))
        controls.columnconfigure(1, weight=1)

        report_frame = ttk.Frame(root, padding=(10, 0, 10, 10))
        report_frame.pack(fill=tk.BOTH, expand=True)
        self.report_text = tk.Text(report_frame, wrap=tk.WORD, state=tk.DISABLED)
        scrollbar = ttk.Scrollbar(
            report_frame, orient=tk.VERTICAL, command=self.report_text.yview
        )
        self.report_text.configure(yscrollcommand=scrollbar.set)
        self.report_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _choose_csv(self) -> None:
        selected = filedialog.askopenfilename(
            title="Choose input CSV",
            filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
        )
        if selected:
            self.csv_path = Path(selected)
            self.path_label.configure(text=selected)
            self.report_text.configure(state=tk.NORMAL)
            self.report_text.delete("1.0", tk.END)
            self.report_text.configure(state=tk.DISABLED)

    def _read_and_validate(self) -> tuple[list[PointRecord], dict[str, list[str]]]:
        if self.csv_path is None:
            raise ValueError("Choose an input CSV file first.")
        records = read_points(self.csv_path)
        return records, validate_points(records)

    def _check_data(self) -> None:
        try:
            _, report = self._read_and_validate()
            self.report_text.configure(state=tk.NORMAL)
            self.report_text.delete("1.0", tk.END)
            self.report_text.insert(tk.END, format_validation_report(report))
            self.report_text.configure(state=tk.DISABLED)
        except (OSError, ValueError) as error:
            messagebox.showerror("Unable to check data", str(error), parent=self.root)

    def _export_geopackage(self) -> None:
        crs = extract_crs_code(self.crs_entry.get())
        try:
            if self.csv_path is None:
                raise ValueError("Choose an input CSV file first.")
            if not crs:
                raise ValueError("Enter a CRS, for example EPSG:32632.")
            CRS.from_user_input(crs)
        except (CRSError, ValueError) as error:
            messagebox.showerror("Unable to export", str(error), parent=self.root)
            return

        output_path = filedialog.asksaveasfilename(
            title="Export GeoPackage",
            defaultextension=".gpkg",
            filetypes=(("GeoPackage files", "*.gpkg"), ("All files", "*.*")),
        )
        if not output_path:
            return

        try:
            records, _ = self._read_and_validate()
            exported = export_geopackage(records, output_path, crs)
            excluded = len(records) - exported
            messagebox.showinfo(
                "Export complete",
                f"Exported {exported} points.\nExcluded {excluded} records "
                "without valid X and Y coordinates.",
                parent=self.root,
            )
        except (DataLayerError, DataSourceError) as error:
            messagebox.showerror(
                "Unable to export",
                f"Error writing GeoPackage: {error}",
                parent=self.root,
            )
        except (CRSError, OSError, ValueError) as error:
            messagebox.showerror("Unable to export", str(error), parent=self.root)


def main() -> None:
    root = tk.Tk()
    TotalStationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
