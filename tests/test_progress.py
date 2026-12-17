from __future__ import annotations

import pytest

from doonroom_db import progress


@pytest.fixture
def terminal(capsys, monkeypatch):
    """Make stdout count as a 40-column terminal."""
    monkeypatch.setattr(progress, "_on_terminal", lambda: True)
    monkeypatch.setenv("COLUMNS", "40")  # read first by shutil.get_terminal_size
    return capsys


def test_overwrites_the_line_on_a_terminal(terminal):
    progress.show("dojin/cat_966405.html?p=0")
    progress.show("dojin/cat_966405.html?p=2")

    assert terminal.readouterr().out == "dojin/cat_966405.html?p=0\rdojin/cat_966405.html?p=2\r"


def test_clear_blanks_the_whole_terminal_line(terminal):
    progress.clear()

    assert terminal.readouterr().out == " " * 39 + "\r"


def test_writes_one_line_each_to_a_log(capsys):
    progress.show("dojin/cat_966405.html?p=0")
    progress.show("dojin/cat_966405.html?p=2")
    progress.clear()

    assert capsys.readouterr().out == "dojin/cat_966405.html?p=0\ndojin/cat_966405.html?p=2\n"
