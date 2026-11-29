from unittest.mock import Mock

from pyogrio.errors import DataLayerError

import TotalStationGUI


def test_extract_crs_code_from_dropdown_entry_and_custom_code():
    assert (
        TotalStationGUI.extract_crs_code(
            "EPSG:32632 - WGS 84 / UTM zone 32N"
        )
        == "EPSG:32632"
    )
    assert TotalStationGUI.extract_crs_code(" EPSG:4326 ") == "EPSG:4326"


class _FakeText:
    def __init__(self):
        self.states = []
        self.deleted = []

    def configure(self, **kwargs):
        self.states.append(kwargs["state"])

    def delete(self, start, end):
        self.deleted.append((start, end))


def test_choosing_new_csv_clears_the_report(monkeypatch, tmp_path):
    gui = TotalStationGUI.TotalStationGUI.__new__(TotalStationGUI.TotalStationGUI)
    csv_path = tmp_path / "new.csv"
    gui.path_label = Mock()
    gui.report_text = _FakeText()
    monkeypatch.setattr(
        TotalStationGUI.filedialog,
        "askopenfilename",
        lambda **_kwargs: str(csv_path),
    )

    gui._choose_csv()

    assert gui.csv_path == csv_path
    gui.path_label.configure.assert_called_once_with(text=str(csv_path))
    assert gui.report_text.deleted == [("1.0", "end")]
    assert gui.report_text.states == ["normal", "disabled"]


def test_gui_shows_pyogrio_export_errors_in_a_message_box(monkeypatch, tmp_path):
    gui = TotalStationGUI.TotalStationGUI.__new__(TotalStationGUI.TotalStationGUI)
    gui.root = object()
    gui.csv_path = tmp_path / "points.csv"
    gui.crs_entry = Mock()
    gui.crs_entry.get.return_value = "EPSG:32632"
    gui._read_and_validate = lambda: (
        [],
        {
            "duplicates": ["  No duplicate IDs."],
            "missing": ["  No missing values."],
            "invalid": ["  No invalid numeric values."],
            "anomalies": ["  No anomalous elevations."],
        },
    )
    showerror = Mock()
    monkeypatch.setattr(
        TotalStationGUI.filedialog,
        "asksaveasfilename",
        lambda **_kwargs: str(tmp_path / "points.gpkg"),
    )
    monkeypatch.setattr(TotalStationGUI, "export_geopackage", _fail_export)
    monkeypatch.setattr(TotalStationGUI.messagebox, "showerror", showerror)

    gui._export_geopackage()

    showerror.assert_called_once()
    assert "Error writing GeoPackage: driver could not create the file" in (
        showerror.call_args.args[1]
    )


def test_gui_exports_with_only_the_crs_code(monkeypatch, tmp_path):
    gui = TotalStationGUI.TotalStationGUI.__new__(TotalStationGUI.TotalStationGUI)
    gui.root = object()
    gui.csv_path = tmp_path / "points.csv"
    gui.crs_entry = Mock()
    gui.crs_entry.get.return_value = "EPSG:32632 - WGS 84 / UTM zone 32N"
    records = [object(), object()]
    gui._read_and_validate = lambda: (
        records,
        {
            "duplicates": ["  No duplicate IDs."],
            "missing": ["  No missing values."],
            "invalid": ["  No invalid numeric values."],
            "anomalies": ["  No anomalous elevations."],
        },
    )
    export = Mock(return_value=1)
    monkeypatch.setattr(
        TotalStationGUI.filedialog,
        "asksaveasfilename",
        lambda **_kwargs: str(tmp_path / "points.gpkg"),
    )
    monkeypatch.setattr(TotalStationGUI, "export_geopackage", export)
    monkeypatch.setattr(TotalStationGUI.messagebox, "showinfo", Mock())

    gui._export_geopackage()

    assert export.call_args.args == (
        records,
        str(tmp_path / "points.gpkg"),
        "EPSG:32632",
    )


def _fail_export(*_args):
    raise DataLayerError("driver could not create the file")
