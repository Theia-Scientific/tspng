#!/usr/bin/env python3

import pytest

from io import BytesIO
from pathlib import Path
from tspng.extraction import (
    extract,
    extract_from_bytes,
    extract_from_file,
    extract_from_files,
    extract_from_folder,
    extract_from_url,
    extract_thumbnails,
    extract_thumbnails_from_file,
    extract_thumbnails_from_files,
    PathDoesNotContainPngs,
)
from tspng.implantation import implant
from tspng.schema.data import Embedded, Meta as Metadata
from tspng.schema.ts import MIME_TYPE as TS_MIME_TYPE, v1, v2
from urllib.error import HTTPError


@pytest.fixture
def example_file_1_url() -> str:
    return "https://bounding-box-instructions.s3.amazonaws.com/example_file_1.ts.png"


@pytest.fixture
def bus_ts_png(bus_jpeg_path: Path, bus_ts_v2_json_path: Path, tmp_path: Path) -> Path:
    dst = tmp_path.joinpath("bus.ts.png")
    implant(Embedded.load(bus_ts_v2_json_path), bus_jpeg_path, dst)
    result = extract(dst)
    assert isinstance(result, Metadata)
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v2.Json)
    return dst


def test_extract_with_file_path(example_file_1_path: Path):
    result = extract(example_file_1_path)
    assert isinstance(result, Metadata)
    assert result.author is not None
    assert result.comment is not None
    assert result.copyright is not None
    assert result.creation_time is not None
    assert result.description is not None
    assert result.title is not None
    assert result.software is not None
    assert result.source is not None
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v1.Json)


def test_extract_with_files(example_file_1_path: Path, example_file_2_path: Path):
    example_file_1_str = str(example_file_1_path)
    example_file_2_str = str(example_file_2_path)
    files = [
        example_file_1_path,
        example_file_2_path,
    ]
    result = extract(files)
    assert isinstance(result, dict)
    assert example_file_1_str in result
    assert isinstance(result[example_file_1_str], Metadata)
    assert result[example_file_1_str].author is not None
    assert result[example_file_1_str].comment is not None
    assert result[example_file_1_str].copyright is not None
    assert result[example_file_1_str].creation_time is not None
    assert result[example_file_1_str].description is not None
    assert result[example_file_1_str].title is not None
    assert result[example_file_1_str].software is not None
    assert result[example_file_1_str].source is not None
    assert len(result[example_file_1_str].embedded) == 1
    assert result[example_file_1_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_1_str].embedded[0].data, v1.Json)
    assert example_file_2_str in result
    assert isinstance(result[example_file_2_str], Metadata)
    assert result[example_file_2_str].author is not None
    assert result[example_file_2_str].comment is not None
    assert result[example_file_2_str].copyright is not None
    assert result[example_file_2_str].creation_time is not None
    assert result[example_file_2_str].description is not None
    assert result[example_file_2_str].title is not None
    assert result[example_file_2_str].software is not None
    assert result[example_file_2_str].source is not None
    assert len(result[example_file_2_str].embedded) == 1
    assert result[example_file_2_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_2_str].embedded[0].data, v1.Json)


def test_extract_with_folder(
    assets_directory_path: Path, example_file_1_path: Path, example_file_2_path: Path
):
    example_file_1_str = str(example_file_1_path)
    example_file_2_str = str(example_file_2_path)
    result = extract(assets_directory_path)
    assert isinstance(result, dict)
    assert example_file_1_str in result
    assert isinstance(result[example_file_1_str], Metadata)
    assert result[example_file_1_str].author is not None
    assert result[example_file_1_str].comment is not None
    assert result[example_file_1_str].copyright is not None
    assert result[example_file_1_str].creation_time is not None
    assert result[example_file_1_str].description is not None
    assert result[example_file_1_str].title is not None
    assert result[example_file_1_str].software is not None
    assert result[example_file_1_str].source is not None
    assert len(result[example_file_1_str].embedded) == 1
    assert result[example_file_1_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_1_str].embedded[0].data, v1.Json)
    assert example_file_2_str in result
    assert isinstance(result[example_file_2_str], Metadata)
    assert result[example_file_2_str].author is not None
    assert result[example_file_2_str].comment is not None
    assert result[example_file_2_str].copyright is not None
    assert result[example_file_2_str].creation_time is not None
    assert result[example_file_2_str].description is not None
    assert result[example_file_2_str].title is not None
    assert result[example_file_2_str].software is not None
    assert result[example_file_2_str].source is not None
    assert len(result[example_file_2_str].embedded) == 1
    assert result[example_file_2_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_2_str].embedded[0].data, v1.Json)


def test_extract_with_url(example_file_1_url: str):
    result = extract(example_file_1_url)
    assert isinstance(result, Metadata)
    assert result.author is not None
    assert result.comment is not None
    assert result.copyright is not None
    assert result.creation_time is not None
    assert result.description is not None
    assert result.title is not None
    assert result.software is not None
    assert result.source is not None
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v1.Json)


def test_extract_with_bytes(example_file_1_path: Path):
    with open(example_file_1_path, "rb") as fh:
        buf = BytesIO(fh.read())
    result = extract(buf)
    assert isinstance(result, Metadata)
    assert result.author is not None
    assert result.comment is not None
    assert result.copyright is not None
    assert result.creation_time is not None
    assert result.description is not None
    assert result.title is not None
    assert result.software is not None
    assert result.source is not None
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v1.Json)


def test_extract_fails():
    with pytest.raises(TypeError):
        _ = extract("Test for failure")


def test_extract_from_bytes(example_file_1_path: Path):
    with open(example_file_1_path, "rb") as fh:
        buf = BytesIO(fh.read())
    result = extract_from_bytes(buf)
    assert isinstance(result, Metadata)
    assert result.author is not None
    assert result.comment is not None
    assert result.copyright is not None
    assert result.creation_time is not None
    assert result.description is not None
    assert result.title is not None
    assert result.software is not None
    assert result.source is not None
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v1.Json)


def test_extract_from_file(example_file_1_path: Path):
    result = extract_from_file(example_file_1_path)
    assert isinstance(result, Metadata)
    assert result.author is not None
    assert result.comment is not None
    assert result.copyright is not None
    assert result.creation_time is not None
    assert result.description is not None
    assert result.title is not None
    assert result.software is not None
    assert result.source is not None
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v1.Json)


def test_extract_from_file_not_exists_fails():
    with pytest.raises(FileNotFoundError):
        _ = extract_from_file(Path("Random/path.png"))


def test_extract_from_file_with_directory_fails(assets_directory_path: Path):
    with pytest.raises(IsADirectoryError):
        _ = extract_from_file(assets_directory_path)


def test_extract_from_files(example_file_1_path: Path, example_file_2_path: Path):
    example_file_1_str = str(example_file_1_path)
    example_file_2_str = str(example_file_2_path)
    files = [
        example_file_1_path,
        example_file_2_path,
    ]
    result = extract_from_files(files)
    assert isinstance(result, dict)
    assert example_file_1_str in result
    assert isinstance(result[example_file_1_str], Metadata)
    assert result[example_file_1_str].author is not None
    assert result[example_file_1_str].comment is not None
    assert result[example_file_1_str].copyright is not None
    assert result[example_file_1_str].creation_time is not None
    assert result[example_file_1_str].description is not None
    assert result[example_file_1_str].title is not None
    assert result[example_file_1_str].software is not None
    assert result[example_file_1_str].source is not None
    assert len(result[example_file_1_str].embedded) == 1
    assert result[example_file_1_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_1_str].embedded[0].data, v1.Json)
    assert example_file_2_str in result
    assert isinstance(result[example_file_2_str], Metadata)
    assert result[example_file_2_str].author is not None
    assert result[example_file_2_str].comment is not None
    assert result[example_file_2_str].copyright is not None
    assert result[example_file_2_str].creation_time is not None
    assert result[example_file_2_str].description is not None
    assert result[example_file_2_str].title is not None
    assert result[example_file_2_str].software is not None
    assert result[example_file_2_str].source is not None
    assert len(result[example_file_2_str].embedded) == 1
    assert result[example_file_2_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_2_str].embedded[0].data, v1.Json)


def test_extract_from_folder(
    assets_directory_path: Path, example_file_1_path: Path, example_file_2_path: Path
):
    example_file_1_str = str(example_file_1_path)
    example_file_2_str = str(example_file_2_path)
    result = extract_from_folder(assets_directory_path)
    assert isinstance(result, dict)
    assert example_file_1_str in result
    assert isinstance(result[example_file_1_str], Metadata)
    assert result[example_file_1_str].author is not None
    assert result[example_file_1_str].comment is not None
    assert result[example_file_1_str].copyright is not None
    assert result[example_file_1_str].creation_time is not None
    assert result[example_file_1_str].description is not None
    assert result[example_file_1_str].title is not None
    assert result[example_file_1_str].software is not None
    assert result[example_file_1_str].source is not None
    assert len(result[example_file_1_str].embedded) == 1
    assert result[example_file_1_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_1_str].embedded[0].data, v1.Json)
    assert example_file_2_str in result
    assert isinstance(result[example_file_2_str], Metadata)
    assert result[example_file_2_str].author is not None
    assert result[example_file_2_str].comment is not None
    assert result[example_file_2_str].copyright is not None
    assert result[example_file_2_str].creation_time is not None
    assert result[example_file_2_str].description is not None
    assert result[example_file_2_str].title is not None
    assert result[example_file_2_str].software is not None
    assert result[example_file_2_str].source is not None
    assert len(result[example_file_2_str].embedded) == 1
    assert result[example_file_2_str].embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result[example_file_2_str].embedded[0].data, v1.Json)


def test_extract_from_folder_fails(example_file_1_path: Path):
    with pytest.raises(NotADirectoryError):
        _ = extract_from_folder(example_file_1_path)


def test_extract_from_folder_fails_with_empty_files(tmp_path: Path):
    with pytest.raises(PathDoesNotContainPngs):
        _ = extract_from_folder(tmp_path)


def test_extract_from_url(example_file_1_url: str):
    result = extract_from_url(example_file_1_url)
    assert isinstance(result, Metadata)
    assert result.author is not None
    assert result.comment is not None
    assert result.copyright is not None
    assert result.creation_time is not None
    assert result.description is not None
    assert result.title is not None
    assert result.software is not None
    assert result.source is not None
    assert len(result.embedded) == 1
    assert result.embedded[0].mime_type == TS_MIME_TYPE
    assert isinstance(result.embedded[0].data, v1.Json)


def test_extract_from_url_fails():
    with pytest.raises(HTTPError):
        _ = extract_from_url(
            "https://bounding-box-instructions.s3.amazonaws.com/example_file_4.ts.png"
        )


def test_extract_thumbnails_with_file(bus_ts_png: Path, tmp_path: Path):
    result = extract_thumbnails(bus_ts_png, dst=tmp_path)
    assert len(result) == 5
    assert isinstance(result, list)
    assert len(result) == 5
    expected_dst = bus_ts_png.parent
    thumbnail_1 = expected_dst.joinpath("1.png")
    assert result[0] == thumbnail_1
    assert thumbnail_1.exists
    assert thumbnail_1.is_file
    thumbnail_2 = expected_dst.joinpath("2.png")
    assert result[1] == thumbnail_2
    assert thumbnail_2.exists
    assert thumbnail_2.is_file
    thumbnail_3 = expected_dst.joinpath("3.png")
    assert result[2] == thumbnail_3
    assert thumbnail_3.exists
    assert thumbnail_3.is_file
    thumbnail_4 = expected_dst.joinpath("4.png")
    assert result[3] == thumbnail_4
    assert thumbnail_4.exists
    assert thumbnail_4.is_file
    thumbnail_5 = expected_dst.joinpath("5.png")
    assert result[4] == thumbnail_5
    assert thumbnail_5.exists
    assert thumbnail_5.is_file


def test_extract_thumbnails_with_files(
    example_file_1_path: Path, example_file_2_path: Path, tmp_path: Path
):
    result = extract_thumbnails(
        [example_file_1_path, example_file_2_path], dst=tmp_path
    )
    assert isinstance(result, dict)
    assert len(result) == 2
    assert str(example_file_1_path) in result
    assert str(example_file_2_path) in result


def test_extract_thumbnails_fails(tmp_path: Path):
    with pytest.raises(TypeError):
        _ = extract_thumbnails(tmp_path, dst=tmp_path)


def test_extract_thumbnails_fails_path_exists(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        _ = extract_thumbnails_from_file(Path("/does/not/exist"), dst=tmp_path)


def test_extract_thumbnails_fails_path_not_file(tmp_path: Path):
    with pytest.raises(IsADirectoryError):
        _ = extract_thumbnails_from_file(tmp_path)


def test_extract_thumbnails_with_original(
    bus_ts_png: Path, bus_jpeg_path: Path, tmp_path: Path
):
    result = extract_thumbnails(bus_ts_png, dst=tmp_path, original=bus_jpeg_path)
    assert isinstance(result, list)
    assert len(result) == 5
    expected_dst = bus_ts_png.parent
    thumbnail_1 = expected_dst.joinpath("1.png")
    assert result[0] == thumbnail_1
    assert thumbnail_1.exists
    assert thumbnail_1.is_file
    thumbnail_2 = expected_dst.joinpath("2.png")
    assert result[1] == thumbnail_2
    assert thumbnail_2.exists
    assert thumbnail_2.is_file
    thumbnail_3 = expected_dst.joinpath("3.png")
    assert result[2] == thumbnail_3
    assert thumbnail_3.exists
    assert thumbnail_3.is_file
    thumbnail_4 = expected_dst.joinpath("4.png")
    assert result[3] == thumbnail_4
    assert thumbnail_4.exists
    assert thumbnail_4.is_file
    thumbnail_5 = expected_dst.joinpath("5.png")
    assert result[4] == thumbnail_5
    assert thumbnail_5.exists
    assert thumbnail_5.is_file


def test_extract_thumbnails_from_file_with_empty_dst(bus_ts_png: Path):
    result = extract_thumbnails(bus_ts_png, dst=None)
    assert isinstance(result, list)
    assert len(result) == 5
    expected_dst = bus_ts_png.parent.joinpath("bus")
    thumbnail_1 = expected_dst.joinpath("1.png")
    assert result[0] == thumbnail_1
    assert thumbnail_1.exists
    assert thumbnail_1.is_file
    thumbnail_2 = expected_dst.joinpath("2.png")
    assert result[1] == thumbnail_2
    assert thumbnail_2.exists
    assert thumbnail_2.is_file
    thumbnail_3 = expected_dst.joinpath("3.png")
    assert result[2] == thumbnail_3
    assert thumbnail_3.exists
    assert thumbnail_3.is_file
    thumbnail_4 = expected_dst.joinpath("4.png")
    assert result[3] == thumbnail_4
    assert thumbnail_4.exists
    assert thumbnail_4.is_file
    thumbnail_5 = expected_dst.joinpath("5.png")
    assert result[4] == thumbnail_5
    assert thumbnail_5.exists
    assert thumbnail_5.is_file


def test_extract_thumbnails_from_files_with_originals(
    bus_ts_png: Path, bus_jpeg_path: Path, tmp_path: Path
):
    result = extract_thumbnails_from_files(
        [bus_ts_png], dst=tmp_path, originals=[bus_jpeg_path]
    )
    assert isinstance(result, dict)
    assert len(result) == 1
    bus_ts_png_key = str(bus_ts_png)
    assert bus_ts_png_key in result
    assert len(result[bus_ts_png_key]) == 5
    expected_dst = bus_ts_png.parent
    thumbnail_1 = expected_dst.joinpath("1.png")
    assert result[bus_ts_png_key][0] == thumbnail_1
    assert thumbnail_1.exists
    assert thumbnail_1.is_file
    thumbnail_2 = expected_dst.joinpath("2.png")
    assert result[bus_ts_png_key][1] == thumbnail_2
    assert thumbnail_2.exists
    assert thumbnail_2.is_file
    thumbnail_3 = expected_dst.joinpath("3.png")
    assert result[bus_ts_png_key][2] == thumbnail_3
    assert thumbnail_3.exists
    assert thumbnail_3.is_file
    thumbnail_4 = expected_dst.joinpath("4.png")
    assert result[bus_ts_png_key][3] == thumbnail_4
    assert thumbnail_4.exists
    assert thumbnail_4.is_file
    thumbnail_5 = expected_dst.joinpath("5.png")
    assert result[bus_ts_png_key][4] == thumbnail_5
    assert thumbnail_5.exists
    assert thumbnail_5.is_file
