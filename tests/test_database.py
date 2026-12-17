from __future__ import annotations

import sqlite3
from contextlib import closing

import pytest

from doonroom_db.database import DoonDatabase


@pytest.fixture(autouse=True)
def _in_tmp_path(tmp_path, monkeypatch):
    """DoonDatabase writes its SQL log to `./log`."""
    monkeypatch.chdir(tmp_path)


def row(page_id, buy_links=(), tags=(), plays=()):
    return {
        "page_id": page_id,
        "article_link": f"https://doonroom.blog.jp/archives/{page_id}.html",
        "post_date": 1704132245,
        "title": f"title {page_id}",
        "body": "body",
        "rating": 8,
        "category": "8点",
        "buy_links": list(buy_links),
        "tags": list(tags),
        "type": "dojin",
        "plays": list(plays),
    }


def query(path, sql):
    with closing(sqlite3.connect(path)) as conn:
        return conn.execute(sql).fetchall()


def test_creates_the_four_tables(tmp_path):
    DoonDatabase(str(tmp_path / "doonroom.db"))
    tables = query(tmp_path / "doonroom.db", "select name from sqlite_master where type = 'table' order by name")
    assert tables == [("link",), ("page",), ("play",), ("tag",)]


def test_pushes_pages_and_their_children(tmp_path):
    db_path = tmp_path / "doonroom.db"
    DoonDatabase(str(db_path)).push(
        [
            row(1, tags=["#a", "#b"], plays=["耳かき"]),
            row(2, tags=["#c"], plays=["添い寝"]),
        ],
    )

    assert query(db_path, "select page_id, title, rating, type from page order by page_id") == [
        (1, "title 1", 8, "dojin"),
        (2, "title 2", 8, "dojin"),
    ]
    assert query(db_path, "select page_id, tag from tag order by page_id, tag") == [(1, "#a"), (1, "#b"), (2, "#c")]
    assert query(db_path, "select page_id, play from play order by page_id") == [(1, "耳かき"), (2, "添い寝")]


def test_categorizes_buy_links_by_shop(tmp_path):
    db_path = tmp_path / "doonroom.db"
    DoonDatabase(str(db_path)).push(
        [
            row(
                1,
                buy_links=[
                    "https://www.dlsite.com/maniax/work/=/product_id/RJ000001.html",
                    "https://www.dmm.co.jp/dc/doujin/-/detail/=/cid=d_000001/",
                    "https://example.com/",
                ],
            ),
        ],
    )

    assert query(db_path, "select type, buy_link from link order by type") == [
        ("dlsite", "https://www.dlsite.com/maniax/work/=/product_id/RJ000001.html"),
        ("dmm", "https://www.dmm.co.jp/dc/doujin/-/detail/=/cid=d_000001/"),
        ("other", "https://example.com/"),
    ]


def test_logs_the_issued_statements(tmp_path):
    DoonDatabase(str(tmp_path / "doonroom.db")).push([row(1)])

    log = (tmp_path / "log").read_text(encoding="utf-8")
    assert "create table page" in log
    assert "insert into page values" in log
