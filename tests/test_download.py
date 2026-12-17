from __future__ import annotations

import io

import pytest

from doonroom_db import download
from doonroom_db.download import Download

ROOT = "http://doonroom.blog.jp/archives/cat_966405.html"


@pytest.fixture
def fake_site(tmp_path, monkeypatch, make_listing, full_article):
    """Serve article pages for ?p=0, 2 and 3 and an empty listing after them."""
    monkeypatch.chdir(tmp_path)
    requested = []

    def urlopen(request, timeout):
        assert timeout == download.TIMEOUT
        url = request.full_url
        requested.append(url)
        page = int(url.rsplit("=", 1)[1])
        body = make_listing(full_article) if page <= 3 else make_listing()
        return io.BytesIO(body.encode("utf-8"))

    monkeypatch.setattr(download.urllib.request, "urlopen", urlopen)
    return requested


def test_walks_the_listing_until_a_page_has_no_article(fake_site):
    Download("dojin", ROOT).get_all_pages()

    # ?p=1 is the same page as ?p=0 on the blog, so it is never requested.
    assert fake_site == [f"{ROOT}?p={page}" for page in (0, 2, 3, 4)]


def test_saves_each_page_under_the_category_directory(fake_site, tmp_path, full_article):
    Download("dojin", ROOT).get_all_pages()

    saved = sorted(path.name for path in (tmp_path / "dojin").iterdir())
    assert saved == ["cat_966405.html?p=0", "cat_966405.html?p=2", "cat_966405.html?p=3"]
    assert full_article in (tmp_path / "dojin" / "cat_966405.html?p=0").read_text(encoding="utf-8")


def test_clears_pages_left_over_from_an_earlier_run(fake_site, tmp_path):
    stale = tmp_path / "dojin" / "cat_966405.html?p=99"
    stale.parent.mkdir()
    stale.write_text("stale", encoding="utf-8")

    Download("dojin", ROOT).get_all_pages()

    assert not stale.exists()


def test_refuses_a_non_http_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="not an http"):
        Download("dojin", "file:///etc/passwd").get_all_pages()
