# pylint: disable=C0114,C0116,R0402,W0613
import zipfile

import pandas as pd

import automotive.data_loader as data_loader
from automotive.data_loader import unzip_raw_data


def create_archive(directory):
    archive_path = directory / "data.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("nested/first.txt", "first file")
        archive.writestr("second.txt", "second file")
    return archive_path


def test_extracts_files_to_destination_and_returns_their_paths(tmp_path):
    archive_path = create_archive(tmp_path)
    destination = tmp_path / "extracted"
    destination.mkdir()

    extracted_files = unzip_raw_data(archive_path, destination)

    assert extracted_files == [
        destination / "nested/first.txt",
        destination / "second.txt",
    ]
    assert extracted_files[0].read_text() == "first file"
    assert extracted_files[1].read_text() == "second file"


def test_defaults_destination_to_archive_parent(tmp_path):
    archive_path = create_archive(tmp_path)

    extracted_files = unzip_raw_data(archive_path)

    assert extracted_files == [
        tmp_path / "nested/first.txt",
        tmp_path / "second.txt",
    ]


def test_returns_empty_list_and_reports_missing_archive(tmp_path, capsys):
    missing_archive = tmp_path / "missing.zip"

    extracted_files = unzip_raw_data(missing_archive)

    assert extracted_files == []
    assert f"Path {missing_archive} does not exists!" in capsys.readouterr().out


def test_returns_empty_list_and_reports_missing_destination(tmp_path, capsys):
    archive_path = create_archive(tmp_path)
    missing_destination = tmp_path / "missing"

    extracted_files = unzip_raw_data(archive_path, missing_destination)

    assert extracted_files == []
    assert f"Path {missing_destination} does not exists!" in capsys.readouterr().out


def test_load_carrier_extracts_archive_when_data_file_is_missing(tmp_path, monkeypatch):
    archive_path = create_archive(tmp_path)
    target_path = tmp_path / "nested/first.txt"
    monkeypatch.setattr(data_loader, "DEFAULT_ZIP_PATH", archive_path)
    read_paths = []

    def fake_read_excel(path, **kwargs):
        read_paths.append(path)
        return pd.DataFrame({"Status": ["Accept", "Reject"]})

    monkeypatch.setattr(data_loader.pd, "read_excel", fake_read_excel)

    result = data_loader.load_carrier(target_path)

    assert target_path.exists()
    assert read_paths == [target_path]
    assert result["Status"].tolist() == [0, 1]


def test_load_carrier_does_not_extract_when_data_file_exists(tmp_path, monkeypatch):
    target_path = tmp_path / "carrier.xlsx"
    target_path.touch()

    def unexpected_extract():
        raise AssertionError("Archive should not be extracted when the file exists")

    monkeypatch.setattr(data_loader, "unzip_raw_data", unexpected_extract)
    monkeypatch.setattr(
        data_loader.pd,
        "read_excel",
        lambda path, **kwargs: pd.DataFrame({"Status": ["Accept"]}),
    )

    result = data_loader.load_carrier(target_path)

    assert result["Status"].tolist() == [0]
