from __future__ import annotations

import sqlite3
from contextlib import closing

import pytest

from doonroom_db import __version__, cli


@pytest.fixture(autouse=True)
def _in_tmp_path(tmp_path, monkeypatch):
    """`ddb` reads ./dojin and ./hypno and writes ./doonroom.db and ./log."""
    monkeypatch.chdir(tmp_path)


def answer(monkeypatch, reply):
    prompts = []

    def fake_input(prompt):
        prompts.append(prompt)
        return reply

    monkeypatch.setattr("builtins.input", fake_input)
    return prompts


def test_version_is_available():
    assert __version__


def test_version_flag_prints_the_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["--version"])
    assert excinfo.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_orders_saved_pages_by_page_number(tmp_path):
    (tmp_path / "dojin").mkdir()
    for page in (100, 2, 0, 10):
        (tmp_path / "dojin" / f"cat_966405.html?p={page}").touch()

    assert [path.rsplit("=", 1)[1] for path in cli.get_filepaths("dojin")] == ["0", "2", "10", "100"]


def test_builds_the_database_from_saved_pages(tmp_path, monkeypatch, make_listing, full_article, minimal_article):
    for category, articles in (("dojin", [full_article]), ("hypno", [minimal_article])):
        (tmp_path / category).mkdir()
        (tmp_path / category / "cat_1.html?p=0").write_text(make_listing(*articles), encoding="utf-8")
    prompts = answer(monkeypatch, "n")

    cli.main([])

    assert prompts == ["Download pages? >> "]
    with closing(sqlite3.connect(tmp_path / "doonroom.db")) as conn:
        pages = conn.execute("select page_id, type from page order by page_id").fetchall()
    assert pages == [(12345678, "dojin"), (87654321, "hypno")]


def test_downloads_both_categories_when_asked(monkeypatch):
    roots = []

    class FakeDownload:
        def __init__(self, category, root):
            roots.append((category, root))

        def get_all_pages(self):
            pass

    monkeypatch.setattr(cli, "Download", FakeDownload)
    answer(monkeypatch, "y")

    cli.main([])

    assert roots == [
        ("dojin", "http://doonroom.blog.jp/archives/cat_966405.html"),
        ("hypno", "http://doonroom.blog.jp/archives/cat_966995.html"),
    ]
