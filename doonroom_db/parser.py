from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict

from bs4 import BeautifulSoup, Tag

from . import progress

if TYPE_CHECKING:
    from collections.abc import Iterable


class ParseUnknownCategory(Exception):
    pass


class DatasDict(TypedDict):
    page_id: int
    article_link: str
    post_date: int
    title: str
    body: str
    rating: int
    category: str
    buy_links: list[str]
    tags: list[str]
    type: str
    plays: list[str]


def _select(tag: Tag, selector: str) -> Tag:
    """Return the first element under `tag` matching `selector`, never None."""
    found = tag.select_one(selector)
    if found is None:
        msg = f"nothing matches {selector!r} in <{tag.name}>"
        raise ValueError(msg)
    return found


class Parser:
    def __init__(self, category: str) -> None:
        """Init."""
        if category not in ["hypno", "dojin"]:
            msg = f"Unknown Category: {category}"
            raise ParseUnknownCategory(msg)
        self.category = category

    def parse(self, path: str) -> list[DatasDict]:
        """Extract required information from the page sources and scrape it."""
        progress.show(path)
        bs = BeautifulSoup(Path(path).read_text(encoding="utf-8"), "lxml")
        pages = bs.find_all("article", attrs={"itemtype": "http://schema.org/BlogPosting"})

        ext_page_data: list[DatasDict] = []
        for page in pages:
            title_link = _select(page, "h1 a")
            article_link = str(title_link["href"])

            hrefs = list(map(self.__extract_href, page.find_all("a", href=True)))

            plays = page.select_one('span[style="color: rgb(238, 102, 0);"],span[style="color:#ee6600"]')

            ext_page_data.append(
                {
                    "page_id": int(re.findall(r"\d+", article_link)[0]),
                    "article_link": article_link,
                    "post_date": int(dt.datetime.fromisoformat(str(_select(page, "time")["datetime"])).timestamp()),
                    "title": title_link.text,
                    "body": _select(page, "div.article-body-inner").get_text(),
                    "rating": self.__get_rate(re.search(r"[■□]{10}　(\d+)", page.get_text())),
                    "category": page.find_all("dd", class_="article-category1")[-1].text,
                    "buy_links": list(
                        {
                            self.__convert_product_from_aff(i)
                            for i in hrefs
                            if i is not None and "doonroom.blog.jp" not in i
                        },
                    ),
                    "tags": self.__extract_text(_select(page, "dl").find_all("a")),
                    "type": self.category,
                    "plays": re.findall(r"\w+", plays.text) if plays else [],
                },
            )

        progress.clear()
        return ext_page_data

    @staticmethod
    def __convert_product_from_aff(link: str) -> str:
        """Convert an affiliated link into a raw link."""
        aff_link = "dlaf/={}link/work/aid/momonoyu/"
        product_path = "work/=/product_"
        return (
            link.replace(aff_link.format("/t/i/"), product_path)
            .replace(aff_link.format("/"), product_path)
            .replace("doonroom-001/", "")
        )

    @staticmethod
    def __get_rate(bar: re.Match[str] | None) -> int:
        """Get rating points from a rating bar; 99 when the page has none."""
        return int(bar.group(1)) if bar is not None else 99

    @staticmethod
    def __extract_text(arr: Iterable[Tag]) -> list[str]:
        """Extract texts from each node in an array."""

        def ext_text_node(v: Tag) -> str | None:
            return v.text if hasattr(v, "text") else None

        return [i for i in map(ext_text_node, arr) if i is not None]

    @staticmethod
    def __extract_href(v: Tag) -> str | None:
        """Extract href from a node."""
        return str(v["href"]) if "href" in v.attrs else None
