from __future__ import annotations

import pytest

from doonroom_db.parser import Parser, ParseUnknownCategory


@pytest.fixture
def listing_path(tmp_path, make_listing, full_article, minimal_article):
    path = tmp_path / "cat_966405.html?p=0"
    path.write_text(make_listing(full_article, minimal_article), encoding="utf-8")
    return str(path)


def test_rejects_an_unknown_category():
    with pytest.raises(ParseUnknownCategory):
        Parser("other")


def test_parses_every_article_on_the_page(listing_path):
    assert [row["page_id"] for row in Parser("dojin").parse(listing_path)] == [12345678, 87654321]


def test_extracts_the_fields_of_a_full_article(listing_path):
    row = Parser("hypno").parse(listing_path)[0]

    assert row["page_id"] == 12345678
    assert row["article_link"] == "https://doonroom.blog.jp/archives/12345678.html"
    assert row["post_date"] == 1704132245  # 2024-01-02T03:04:05+09:00
    assert row["title"] == "Full article"
    assert "Body text." in row["body"]
    assert row["rating"] == 8
    assert row["category"] == "8点"
    assert row["tags"] == ["#tagA", "#tagB"]
    assert row["plays"] == ["耳かき", "添い寝", "左右"]
    assert row["type"] == "hypno"


def test_turns_affiliate_links_into_product_links(listing_path):
    row = Parser("dojin").parse(listing_path)[0]

    # The order comes from a set, so only the contents are stable.
    assert sorted(row["buy_links"]) == [
        "https://al.fanza.co.jp/?lurl=https%3A%2F%2Fwww.dmm.co.jp%2F&af_id=doonroom-001",
        "https://dlaf.jp/home/work/=/product_id/RJ000001.html",
        "https://www.dlsite.com/maniax/work/=/product_id/RJ000001.html",
    ]


def test_falls_back_when_an_article_has_no_rating_links_or_tags(listing_path):
    row = Parser("dojin").parse(listing_path)[1]

    assert row["rating"] == 99
    assert row["buy_links"] == []
    assert row["tags"] == []
    assert row["plays"] == ["催眠", "暗示"]
    assert row["category"] == "その他"


def test_returns_nothing_for_a_page_without_articles(tmp_path, make_listing):
    path = tmp_path / "cat_966405.html?p=9"
    path.write_text(make_listing(), encoding="utf-8")
    assert Parser("dojin").parse(str(path)) == []
