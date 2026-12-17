from __future__ import annotations

import shutil
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

from . import progress

TIMEOUT = 60
"""Seconds to wait on a listing page before giving up, so a stalled connection fails the run."""


class Download:
    def __init__(self, category: str, root: str) -> None:
        """Init."""
        self.category = category
        self.save_dir = Path(self.category)
        self.root = root

    def get_all_pages(self) -> None:
        """Get pages till a page without an article is shown."""
        shutil.rmtree(self.save_dir, ignore_errors=True)
        self.save_dir.mkdir(parents=True, exist_ok=True)

        for pagenation in range(1000):
            if pagenation == 1:
                continue

            page_param = f"?p={pagenation}"
            filename = self.root[(self.root.rfind("/") + 1) :] + page_param
            url = self.root + page_param
            progress.show(url)

            if not url.lower().startswith("http"):
                msg = f"not an http(s) URL: {url}"
                raise ValueError(msg)

            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
                source = response.read().decode("utf-8")

            if self.__check_article_exist(source):
                self.__save_file(source, filename)
            else:
                break

        progress.clear()

    @staticmethod
    def __check_article_exist(source: str) -> bool:
        """Judge if articles exists in a source."""
        articles = BeautifulSoup(source, "lxml").find_all(
            "article",
            attrs={"itemtype": "http://schema.org/BlogPosting"},
        )
        return len(articles) != 0

    def __save_file(self, source: str, filename: str) -> None:
        """Save source as a file."""
        (self.save_dir / filename).write_text(f"{source}\n", encoding="utf-8")
