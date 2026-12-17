"""Command line entry point for doonroom-db."""

from __future__ import annotations

import shutil
from argparse import ArgumentDefaultsHelpFormatter, ArgumentParser, Namespace, RawDescriptionHelpFormatter
from pathlib import Path
from typing import TYPE_CHECKING

from . import __version__
from .database import DoonDatabase
from .download import Download
from .parser import Parser

if TYPE_CHECKING:
    from .parser import DatasDict


class HelpFormatter(ArgumentDefaultsHelpFormatter, RawDescriptionHelpFormatter):
    """Show argument defaults while keeping the description's own line breaks."""


def parse_args(args: list[str] | None = None) -> Namespace:
    """Parse the command line.

    Args:
        args: Arguments to parse instead of `sys.argv[1:]`. Used by the tests.

    Returns:
        The parsed arguments.
    """
    parser = ArgumentParser(
        prog="ddb",
        description="同人音声の部屋 (http://doonroom.blog.jp/) Unofficial DB",
        formatter_class=lambda prog: HelpFormatter(
            prog,
            width=shutil.get_terminal_size(fallback=(120, 50)).columns,
            max_help_position=40,
        ),
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return parser.parse_args(args)


def get_filepaths(dirpath: str) -> list[str]:
    """Get the file paths in the specified directory."""

    def extract_page_number(v: str) -> int:
        return int(v[-3:].replace("p", "").replace("=", ""))

    # `[!.]*` skips dotfiles, as `glob.glob("*")` did.
    return sorted((str(path) for path in Path(dirpath).glob("[!.]*")), key=extract_page_number)


def main(args: list[str] | None = None) -> None:
    """Download the category listings if asked to, then build `doonroom.db` from them."""
    parse_args(args)
    if input("Download pages? >> ") == "y":
        Download("dojin", "http://doonroom.blog.jp/archives/cat_966405.html").get_all_pages()
        Download("hypno", "http://doonroom.blog.jp/archives/cat_966995.html").get_all_pages()

    parsed_data: list[DatasDict] = []
    for category in ("dojin", "hypno"):
        parser = Parser(category)
        for path in get_filepaths(category):
            parsed_data.extend(parser.parse(path))

    DoonDatabase("doonroom.db").push(parsed_data)


if __name__ == "__main__":
    main()
