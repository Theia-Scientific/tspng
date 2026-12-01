#!/usr/bin/env python3

import logging
import sys
import typer

from collections.abc import Sequence
from pathlib import Path
from pydantic import TypeAdapter
from tspng import __app_name__, __version__, extraction, implantation, PNG_FILE_EXT
from tspng.schema.data import Meta as Metadata
from tspng.schema.ts import FILE_EXT as TS_FILE_EXT
from typing import Annotated

LOGGER: logging.Logger = logging.getLogger(__name__)

PREFIX: str = f"{__app_name__.upper()}"

app = typer.Typer()
extract_app = typer.Typer()
app.add_typer(extract_app, help="Read data from PNG files.", name="extract")


def map_verbosity(count: int) -> str:
    if count == 1:
        log_level = "INFO"
    elif count >= 2:
        log_level = "DEBUG"
    else:
        log_level = "WARNING"
    return log_level


def version_callback(value: bool):
    if value:
        print(f"{__app_name__} {__version__}")
        raise typer.Exit()


@extract_app.command(
    help="Extract meta and embedded data from TS PNG files.", name="data"
)
def extract_data(
    inputs: Annotated[list[Path], typer.Argument(help="PNG image files.")],
):
    extractions = extraction.extract_from_files(inputs)
    if len(extractions) > 1:
        print(
            TypeAdapter(dict[str, Metadata])
            .dump_json(extractions, exclude_none=True)
            .decode("UTF-8")
        )
    else:
        key = list(extractions.keys())[0]
        print(extractions[key].model_dump_json(exclude_none=True))


@extract_app.command(
    help="Extract object images, aka thumbnails, from TS PNG files.", name="thumbnails"
)
def extract_thumbnails(
    png: Annotated[Path, typer.Argument(help="The TS PNG image file.")],
    original: Annotated[
        Path | None, typer.Argument(help="The original image file.")
    ] = None,
    output: Annotated[
        Path | None, typer.Option("-o", "--output", help="Destination for thumbnails")
    ] = None,
    output_file_ext: Annotated[
        str,
        typer.Option(
            "-O",
            "--output-file-ext",
            help=(
                "The file extension for each thumbnail image file. The "
                "extension also determines the image file format."
            ),
        ),
    ] = PNG_FILE_EXT,
    padding: Annotated[
        int,
        typer.Option(
            "-p",
            "--padding",
            help=(
                "The space between the object's bounding box and the thumbnail "
                "image border."
            ),
        ),
    ] = extraction.DEFAULT_PADDING,
):
    extractions = extraction.extract_thumbnails_from_file(
        png,
        dst=output,
        dst_file_ext=output_file_ext,
        original=original,
        padding=padding,
    )
    print(
        TypeAdapter(Sequence[Path])
        .dump_json(extractions, exclude_none=True)
        .decode("UTF-8")
    )


@app.command(help="Write data to PNG image files.")
def implant(
    data_file: Annotated[Path, typer.Argument(help="A data file.")],
    png_file: Annotated[Path, typer.Argument(help="A PNG image file.")],
):
    implantation.implant(data_file, png_file, png_file.with_suffix(TS_FILE_EXT))


@app.callback()
def main(
    verbose: Annotated[
        int,
        typer.Option(
            "--verbose",
            "-v",
            help="Print debugging statements to STDERR.",
            count=True,
        ),
    ] = 0,
    version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            help="Prints the version to STDOUT",
            callback=version_callback,
            is_eager=True,
        ),
    ] = None,
):
    logging.basicConfig(stream=sys.stderr, level=map_verbosity(verbose))
    LOGGER.debug(f"version={version}")
    LOGGER.debug(f"verbose={verbose}")


if __name__ == "__main__":
    app(prog_name=__app_name__)
