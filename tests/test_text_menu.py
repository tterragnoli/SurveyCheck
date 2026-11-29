from pathlib import Path

from pyogrio.errors import DataLayerError

import SurveyCheckMenu


def test_add_gpkg_extension_preserves_existing_suffix():
    assert SurveyCheckMenu._add_gpkg_extension(Path("survey_29.11")) == Path(
        "survey_29.11.gpkg"
    )


def _provide_input(monkeypatch, responses):
    answers = iter(responses)
    prompts = []

    def fake_input(prompt=""):
        prompts.append(prompt)
        return next(answers)

    monkeypatch.setattr("builtins.input", fake_input)
    return prompts


def test_choose_csv_keeps_previous_file_for_missing_path_and_folder(
    monkeypatch, tmp_path, capsys
):
    csv_path = tmp_path / "valid.csv"
    csv_path.write_text("id,x,y,z,codice\n", encoding="utf-8")
    folder_path = tmp_path / "folder"
    folder_path.mkdir()
    missing_path = tmp_path / "missing.csv"
    prompts = _provide_input(
        monkeypatch,
        [
            "1",
            str(csv_path),
            "1",
            str(missing_path),
            "1",
            str(folder_path),
            "5",
        ],
    )

    SurveyCheckMenu.main()

    output = capsys.readouterr().out
    assert f"Input CSV file does not exist: {missing_path}" in output
    assert f"Input path is a folder, not a CSV file: {folder_path}" in output
    assert output.count(f"Input CSV: {csv_path}") == 3


def test_export_adds_gpkg_extension_and_rejects_folder(
    monkeypatch, tmp_path, capsys
):
    csv_path = tmp_path / "valid.csv"
    csv_path.write_text("id,x,y,z,codice\n", encoding="utf-8")
    folder_path = tmp_path / "folder"
    folder_path.mkdir()
    exported_paths = []
    monkeypatch.setattr(
        SurveyCheckMenu,
        "export_geopackage",
        lambda _records, path, _crs: exported_paths.append(Path(path)) or 0,
    )
    prompts = _provide_input(
        monkeypatch,
        [
            "1",
            str(csv_path),
            "2",
            "EPSG:32632",
            "4",
            str(folder_path),
            "4",
            str(tmp_path / "existing"),
            "n",
            "4",
            str(tmp_path / "output"),
            "5",
        ],
    )
    (tmp_path / "existing.gpkg").touch()

    SurveyCheckMenu.main()

    output = capsys.readouterr().out
    assert f"Output path is a folder, not a GeoPackage file: {folder_path}" in output
    assert any(
        f"{tmp_path / 'existing.gpkg'} already exists. Overwrite?" in prompt
        for prompt in prompts
    )
    assert exported_paths == [tmp_path / "output.gpkg"]


def test_export_reports_pyogrio_errors_and_returns_to_menu(
    monkeypatch, tmp_path, capsys
):
    csv_path = tmp_path / "valid.csv"
    csv_path.write_text("id,x,y,z,codice\n", encoding="utf-8")

    def fail_export(*_args):
        raise DataLayerError("driver could not create the file")

    monkeypatch.setattr(SurveyCheckMenu, "export_geopackage", fail_export)
    _provide_input(
        monkeypatch,
        [
            "1",
            str(csv_path),
            "2",
            "EPSG:32632",
            "4",
            str(tmp_path / "output.gpkg"),
            "5",
        ],
    )

    SurveyCheckMenu.main()

    output = capsys.readouterr().out
    assert "Error writing GeoPackage: driver could not create the file" in output
    assert "Goodbye." in output
