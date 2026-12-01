#!/usr/bin/env python3

import logging
import os
import sys
import typer

from pathlib import Path
from pydantic import TypeAdapter
from PIL import Image
from tspng import __app_name__, __version__, extraction, implantation
from tspng.schema.data import Meta as Metadata
from tspng.schema.ts import FILE_EXT as TS_FILE_EXT, v2
from typing import Annotated

LOGGER: logging.Logger = logging.getLogger(__name__)

PREFIX: str = f"{__app_name__.upper()}"

app = typer.Typer()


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


@app.command()
def extract(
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


@app.command()
def thumbnails(
    inputs: Annotated[list[Path], typer.Argument(help="PNG image files.")],
    padding: Annotated[
        int,
        typer.Option(
            "--padding",
            help="The space between the object's bounding box and the thumbnail image border.",
        ),
    ] = 10,
):
    for input in inputs:
        metadata = extraction.extract_from_file(input)
        annotations: list[v2.Annotation] = []
        for embedded in metadata.embedded:
            if isinstance(embedded.data, v2.Json):
                annotations.extend(embedded.data.annotations)
        dst_dir = input.parent.joinpath(input.stem)
        LOGGER.debug(f"{dst_dir=}")
        os.makedirs(dst_dir, exist_ok=True)
        im = Image.open(input)
        image_width_px, image_height_px = im.size
        LOGGER.debug(f"{image_height_px=}")
        LOGGER.debug(f"{image_width_px=}")
        for index, annotation in enumerate(annotations):
            LOGGER.debug(f"{annotation=}")
            x_px = int(annotation.x.n * image_width_px)
            LOGGER.debug(f"{x_px=}")
            y_px = int(annotation.y.n * image_height_px)
            LOGGER.debug(f"{y_px=}")
            width_px = int(annotation.width.n * image_width_px)
            LOGGER.debug(f"{width_px=}")
            height_px = int(annotation.height.n * image_height_px)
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
            cropped.save(dst_dir.joinpath(f"{index}.png"))


@app.command()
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
