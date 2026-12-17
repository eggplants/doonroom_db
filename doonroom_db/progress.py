"""Progress lines that overwrite each other on a terminal and stay one per line in a log."""

from __future__ import annotations

import shutil
import sys


def _on_terminal() -> bool:
    return sys.stdout.isatty()


def show(message: str) -> None:
    """Print one progress line and write it out at once.

    On a terminal each line overwrites the previous one. Anywhere else, such as
    the log of a CI job, every line ends with a newline, so the log shows the
    crawl as it goes instead of one `\\r`-joined line at the end.
    """
    print(message, end="\r" if _on_terminal() else "\n", flush=True)


def clear() -> None:
    """Blank the progress line on a terminal; elsewhere there is nothing to blank."""
    if _on_terminal():
        print(" " * (shutil.get_terminal_size().columns - 1), end="\r", flush=True)
