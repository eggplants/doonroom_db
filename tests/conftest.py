from __future__ import annotations

import pytest

# Synthetic markup that copies the shape of a doonroom.blog.jp category listing:
# the parser keys on the BlogPosting <article>, the first <dl> (tags) and the
# last `dd.article-category1`, so the footer's own <dl>s are kept in place.
ARTICLE = """\
<article class="article" itemscope itemtype="http://schema.org/BlogPosting">
<header class="article-header">
  <p class="article-date"><time datetime="{posted}" itemprop="datePublished">posted</time></p>
  <h1 class="article-title" itemprop="name">
    <a href="https://doonroom.blog.jp/archives/{page_id}.html" itemprop="url">{title}</a>
  </h1>
</header>
<div class="article-body"><div class="article-body-inner">
{body}
<dl class="article-tags"><dt>タグ ：</dt>{tags}</dl>
</div></div>
<footer class="article-footer"><ul class="article-meta">
  <li class="article-comment-count"><dl><dt>コメント数:</dt>
    <dd><a href="https://doonroom.blog.jp/archives/{page_id}.html#comments">0 コメント</a></dd>
  </dl></li>
  <li class="article-category"><dl><dt>カテゴリ:</dt>
    <dd class="article-category1"><a href="https://doonroom.blog.jp/archives/cat_1.html">{category}</a></dd>
  </dl></li>
</ul></footer>
</article>
"""

FULL_ARTICLE = ARTICLE.format(
    posted="2024-01-02T03:04:05+09:00",
    page_id=12345678,
    title="Full article",
    body="""\
<a href="https://dlaf.jp/home/dlaf/=/t/i/link/work/aid/momonoyu/id/RJ000001.html"><img src="https://img.dlsite.jp/x.jpg"></a>
<br />Body text.
<br /><span style="color: rgb(238, 102, 0);"><strong>耳かき、添い寝（左右）</strong></span>です。
<br /><span style="font-size: large;">オススメ度</span> <br /><span style="font-size: large;">■■■■■■■■□□　8点</span>
<br /><a href="https://www.dlsite.com/maniax/dlaf/=/link/work/aid/momonoyu/id/RJ000001.html">体験版</a>
<br /><a href="https://al.fanza.co.jp/?lurl=https%3A%2F%2Fwww.dmm.co.jp%2F&amp;af_id=doonroom-001">FANZA</a>
""",
    tags='<dd><a href="https://doonroom.blog.jp/tag/a">#tagA</a></dd><dd><a href="https://doonroom.blog.jp/tag/b">#tagB</a></dd>',
    category="8点",
)

MINIMAL_ARTICLE = ARTICLE.format(
    posted="2023-06-07T08:09:10+09:00",
    page_id=87654321,
    title="Minimal article",
    body='<br />No rating here.\n<br /><span style="color:#ee6600">催眠, 暗示</span>',
    tags="",
    category="その他",
)


def listing(*articles: str) -> str:
    """Wrap articles into a category listing page."""
    return "<html><body>\n" + "".join(articles) + "</body></html>\n"


@pytest.fixture
def full_article() -> str:
    return FULL_ARTICLE


@pytest.fixture
def minimal_article() -> str:
    return MINIMAL_ARTICLE


@pytest.fixture
def make_listing():
    return listing
