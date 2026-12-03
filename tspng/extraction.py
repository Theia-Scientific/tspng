#!/usr/env/bin python3

import errno
import io
import logging
import os
import urllib.request

from collections.abc import Sequence
from pathlib import Path
from PIL import Image
from tspng import PNG_FILE_EXT
from tspng.schema.data import Meta as Metadata
from tspng.schema.ts import v2
from urllib.parse import urlparse

DEFAULT_PADDING: int = 10
LOGGER: logging.Logger = logging.getLogger(__name__)


class PathDoesNotContainPngs(Exception):
    def __init__(self, path: os.PathLike[str], msg: str = ""):
        self.path: os.PathLike[str] = path
        super().__init__(msg)


def extract(
    src: str | os.PathLike[str] | io.BytesIO | Sequence[os.PathLike[str]],
) -> Metadata | dict[str, Metadata]:
    """
    Returns the metadata from a TS PNG file as either a dictionary-like object
    if a single file is extracted or a dictionary with the keys as the paths to
    the files if multiple files are extracted.

    Parameters:
        src (str, Path, io.BytesIO, List[str]): The path, byte stream, files, or
            URL to a file.

    Returns:
        (Metadata, dict): A dictionary-like object or a dictionary with the keys
            as the paths to the files and the values as a dictionary-like object
            containing the metadata

    Raises:
        TypeError: If not a BytesIO object, file, list of files, or folder
    """
    if isinstance(src, io.BytesIO):
        return extract_from_bytes(src)
    elif isinstance(src, os.PathLike) and os.path.isfile(src):
        return extract_from_file(src)
    elif isinstance(src, list):
        return extract_from_files(src)
    elif isinstance(src, Path) and os.path.isdir(src):
        return extract_from_folder(Path(src))
    elif urlparse(str(src))[0] != "":
        return extract_from_url(str(src))
    else:
        msg = f"{src} is not a BytesIO object, file, list of files, or folder."
        LOGGER.error(msg)
        raise TypeError(msg)


def extract_from_bytes(buffer: io.BytesIO) -> Metadata:
    """
    Returns the metadata from a TS PNG byte stream as a dictionary-like object.

    Parameters:
        buffer (BytesIO): Path to a byte stream

    Returns:
        (Metadata): A dictionary-like object containing the metadata from the TS
            PNG file

    Raises:
        TypeError: If buffer is not BytesIO
        Exception: If image is not a PNG
    """
    return Metadata.load(buffer)


def extract_from_file(path: os.PathLike[str]) -> Metadata:
    """
    Returns the metadata from a TS PNG file as a dictionary-like object.

    Parameters:
        path (str): Path to a file as a string

    Returns:
        (Metadata): A dictionary-like object containing the TS PNG file metadata

    Raises:
        Exception: If path does not exist
        Exception: If path is not a file
        Exception: If image is not a PNG
    """
    if not os.path.exists(path):
        LOGGER.error(f"The '{path}' path does not exist.")
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), path)
    if not os.path.isfile(path):
        LOGGER.error(f"The '{path}' path is not a file.")
        raise IsADirectoryError(errno.EISDIR, os.strerror(errno.EISDIR), path)
    return Metadata.load(path)


def extract_from_files(paths: Sequence[os.PathLike[str]]) -> dict[str, Metadata]:
    """
    Returns a dictionary of dictionary-like objects from a list of TS PNG file
    paths, where the keys are the paths to the files.

    Parameters:
        path (list[str]): List of file paths

    Returns:
        (dict): Dictionary containing metadata of each file
    """
    nested_dict: dict[str, Metadata] = {}
    for path in paths:
        nested_dict[str(path)] = extract_from_file(path)
    return nested_dict


def extract_from_folder(path: os.PathLike[str]) -> dict[str, Metadata]:
    """
    Returns a dictionary of dictionary-like objects containing the metadata from
    a folder of TS PNG file paths. The keys are the file paths.

    Parameters:
        path (str): A path to a folder

    Returns:
        (Metadata): A dictionary-like object containing the metadata of each file

    Raises:
        Exception: If path is not a directory
        Exception: If path does not contain a PNG file
    """
    if not os.path.isdir(path):
        LOGGER.error(f"The '{path}' is not a directory.")
        raise NotADirectoryError(errno.ENOTDIR, os.strerror(errno.ENOTDIR), path)
    file_list = [
        Path(os.path.join(path, file))
        for file in os.listdir(path)
        if os.path.splitext(file)[1] == PNG_FILE_EXT
    ]
    if file_list == []:
        LOGGER.error(f"The '{path}' does not contain PNG files.")
        raise PathDoesNotContainPngs(path)
    return extract_from_files(file_list)


def extract_from_url(url: str) -> Metadata:
    """
    Returns the metadata from a TS PNG URL as a TS PNG JSON object.

    Parameters:
        url (str): URL to a TS PNG file

    Returns:
        (Metadata): An dictionary-like object containing the file metadata

    Raises:
        Exception: If the image cannot be obtained from the URL
    """
    response = urllib.request.urlopen(url)
    img_data = response.read()
    return Metadata.load(io.BytesIO(img_data))


def extract_thumbnails(
    src: os.PathLike[str] | Sequence[os.PathLike[str]],
    dst: os.PathLike[str] | None = None,
    dst_file_ext: str = PNG_FILE_EXT,
    original: os.PathLike[str] | None = None,
    originals: Sequence[os.PathLike[str] | None] | None = None,
    padding: int = DEFAULT_PADDING,
) -> Sequence[Path] | dict[str, Sequence[Path]]:
    """
    Creates a separate image, or thumbnail, for each annotation in the TS PNG.

    Parameters:
        dst (os.PathLike[str]): The destination directory for the thumbnails.
            If `None`, then a directory with the same name as the source TS PNG
            file will be created in the same directory as the TS PNG file.
        dst_file_ext (str): The file extension for the thumbnail image file.
            This also determines the destination image file format.
        original (os.PathLike[str], None): The path to the original image file.
            If `None`, then the TS PNG will be used as the original image file. The
            TS PNG can be a different size from the original image with inference
            and include compression artifacts. If not `None`, then the thumbnails
            are extracted from the original image based on the embedded annotations
            in the TS PNG.
        originals (Sequence[os.PathLike[str], None], None): A list of paths to
            the original image file instead of the TS PNG file.
        padding (int): The space in pixels (px) between the bounding box of the
            annotation and the thumbnail image edges.
        path (str): Path to a file as a string.

    Returns:
        (Sequence[Path]): A list of Paths to each thumbnail image.
    """
    if isinstance(src, Path) and os.path.isfile(src):
        return extract_thumbnails_from_file(
            src, dst=dst, dst_file_ext=dst_file_ext, original=original, padding=padding
        )
    elif isinstance(src, list):
        return extract_thumbnails_from_files(
            src,
            dst=dst,
            dst_file_ext=dst_file_ext,
            originals=originals,
            padding=padding,
        )
    else:
        msg = f"{src} is not a path to a file or list of paths to files."
        LOGGER.error(msg)
        raise TypeError(msg)


def extract_thumbnails_from_file(
    path: os.PathLike[str],
    dst: os.PathLike[str] | None = None,
    dst_file_ext: str = PNG_FILE_EXT,
    original: os.PathLike[str] | None = None,
    padding: int = DEFAULT_PADDING,
) -> Sequence[Path]:
    """
    Creates a separate image, or thumbnail, for each annotation in the TS PNG.

    Parameters:
        dst (os.PathLike[str]): The destination directory for the thumbnails.
            If `None`, then a directory with the same name as the source TS PNG
            file will be created in the same directory as the TS PNG file.
        dst_file_ext (str): The file extension for the thumbnail image file.
            This also determines the destination image file format.
        original (os.PathLike[str], None): The path to the original image file.
            If `None`, then the TS PNG will be used as the original image file. The
            TS PNG can be a different size from the original image with inference
            and include compression artifacts. If not `None`, then the thumbnails
            are extracted from the original image based on the embedded annotations
            in the TS PNG.
        padding (int): The space in pixels (px) between the bounding box of the
            annotation and the thumbnail image edges.
        path (str): Path to a file as a string.

    Returns:
        (Sequence[Path]): A list of Paths to each thumbnail image.

    Raises:
        FileNotFoundError: File not found.
        IsADirectoryError: Path is to a directory instead of a file.
    """
    if not os.path.exists(path):
        LOGGER.error(f"The '{path}' path does not exist.")
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), path)
    if not os.path.isfile(path):
        LOGGER.error(f"The '{path}' path is not a file.")
        raise IsADirectoryError(errno.EISDIR, os.strerror(errno.EISDIR), path)
    metadata = extract_from_file(path)
    annotations: list[v2.Annotation] = []
    fov: v2.FieldOfView | None = None
    for embedded in metadata.embedded:
        # TODO: Add v1 support. This will require calculating normalized units
        # from the `bbox` field, which is in pixels.
        if isinstance(embedded.data, v2.Json):
            annotations.extend(embedded.data.annotations)
            fov = embedded.data.field_of_view
            break
    LOGGER.debug(f"{len(annotations)=}")
    LOGGER.debug(f"{fov=}")
    if original is None:
        src = Path(path)
    else:
        src = Path(original)
    LOGGER.debug(f"{src=}")
    im = Image.open(src)
    image_width_px, image_height_px = im.size
    LOGGER.debug(f"{image_height_px=}")
    LOGGER.debug(f"{image_width_px=}")
    if fov is None:
        fov_xywh_px = (0, 0, image_width_px, image_height_px)
    else:
        fov_xywh_px = (
            int(fov.x.n * image_width_px),
            int(fov.y.n * image_height_px),
            int(fov.width.n * image_width_px),
            int(fov.height.n * image_height_px),
        )
    LOGGER.debug(f"{fov_xywh_px=}")
    if dst is None:
        dst_dir = src.parent.joinpath(src.stem.replace(".ts", ""))
    else:
        dst_dir = Path(dst)
    LOGGER.debug(f"{dst_dir=}")
    os.makedirs(dst_dir, exist_ok=True)
    dst_file_paths: list[Path] = []
    for annotation in annotations:
        LOGGER.debug(f"{annotation=}")
        x_px = int(fov_xywh_px[0] + annotation.x.n * fov_xywh_px[2])
        LOGGER.debug(f"{x_px=}")
        y_px = int(fov_xywh_px[1] + annotation.y.n * fov_xywh_px[3])
        LOGGER.debug(f"{y_px=}")
        width_px = int(annotation.width.n * fov_xywh_px[2])
        LOGGER.debug(f"{width_px=}")
        height_px = int(annotation.height.n * fov_xywh_px[3])
        LOGGER.debug(f"{height_px=}")
        left = max(0, x_px - int(padding / 2))
        right = min(
            int(image_width_px),
            x_px + width_px + int(padding / 2),
        )
        upper = max(0, y_px - int(padding / 2))
        lower = min(
            int(image_height_px),
            y_px + height_px + int(padding / 2),
        )
        LOGGER.debug(f"{left=}, {upper=}, {right=}, {left=}")
        cropped = im.crop((left, upper, right, lower))
        dst_file_path = dst_dir.joinpath(f"{annotation.id}{dst_file_ext}")
        cropped.save(dst_file_path)
        dst_file_paths.append(dst_file_path)
    return dst_file_paths


def extract_thumbnails_from_files(
    paths: Sequence[os.PathLike[str]],
    dst: os.PathLike[str] | None = None,
    dst_file_ext: str = PNG_FILE_EXT,
    originals: Sequence[os.PathLike[str] | None] | None = None,
    padding: int = DEFAULT_PADDING,
) -> dict[str, Sequence[Path]]:
    """
    Creates a separate image, or thumbnail, for each annotation in the TS PNG.

    Parameters:
        dst (os.PathLike[str]): The destination directory for the thumbnails.
            If `None`, then a directory with the same name as the source TS PNG
            file will be created in the same directory as the TS PNG file.
        dst_file_ext (str): The file extension for the thumbnail image file.
            This also determines the destination image file format.
        originals (Sequence[os.PathLike[str], None], None): A list of paths to
            the original image file instead of the TS PNG file.
        padding (int): The space in pixels (px) between the bounding box of the
            annotation and the thumbnail image edges.
        paths (Sequence[str]): The paths to files as a string

    Returns:
        (dist[str, Sequence[Path]]): A dictionary object of the paths for each
        thumbnail image grouped by the path of the source TS PNG file.
    """
    results: dict[str, Sequence[Path]] = {}
    if originals is None:
        orgs = [None for _ in range(len(paths))]
    else:
        orgs = originals
    for path, original in zip(paths, orgs):
        thumbnails = extract_thumbnails_from_file(
            path, dst=dst, dst_file_ext=dst_file_ext, original=original, padding=padding
        )
        results[str(path)] = thumbnails
    return results
