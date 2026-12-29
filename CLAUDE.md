# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A scraper that builds an unofficial SQLite database of the reviews on
[同人音声の部屋](http://doonroom.blog.jp/). `ddb` walks the 同人音声 (`dojin`) and
催眠音声 (`hypno`) category listings, saves every listing page, parses the
articles on them and writes `page`, `link`, `tag` and `play` tables into
`./doonroom.db`. `data.yml` runs it monthly from an empty directory and
replaces `doonroom.db.zip` and `doonroom_my.sql.zip` (the MySQL dump made by
`scripts/sqlite_mysql_conv.py`) on the `v0.0.0` release. It never restores the
last snapshot first: `ddb` fetches every page again and appends to an existing
database, so a restored one would end up with every row twice.

Everything is relative to the working directory: `./dojin`, `./hypno`,
`./doonroom.db` and the SQL log `./log`. The only runtime dependencies are
`beautifulsoup4` and `lxml`; downloads use `urllib` from the standard library.

## Commands

Dependencies are managed with [uv](https://docs.astral.sh/uv/) and every task is
defined in `mise.toml`, which is the canonical list.

```bash
uv sync --all-groups                   # install runtime + dev + docs groups
mise run pytest                        # run the test suite
uv run pytest tests/test_cli.py::test_version_is_available  # a single test
mise run ruff                          # format + autofix (uv format)
mise run ty                            # type check (uvx ty check)
mise run pymarkdown                    # markdown lint
mise run pyproject-fmt                 # normalize pyproject.toml
mise run pre-commit                    # ruff + ty + pymarkdown + pyproject-fmt
mise run ci                            # pre-commit + pytest-cov -- what CI runs
mise run build                         # build sdist + wheel
mise run docs                          # pdoc API docs into ./docs
mise run pinup                         # update the pinned action/image digests
mise run renovate-validate             # check .github/renovate.json
mise run renovate-dry-run              # report what Renovate would raise, changing nothing
```

Renovate (`.github/renovate.json`) raises the action and image digests, the tools in
`mise.toml` and `uv.lock` once a month. The tool versions in `mise.toml` are exact for its
sake: it leaves a tool set to `latest` alone.

The venv is tied to the absolute repo path (`uv sync` bakes it into script shebangs). If the
repo directory gets renamed or moved, delete `.venv/` and `uv sync` again rather than debugging
"No such file or directory" / `ModuleNotFoundError` -- it is a stale interpreter path, not a
code bug.

Lint config lives in `pyproject.toml`: Ruff with `lint.select = ["ALL"]` and `line-length = 120`.
Prefer a targeted `lint.per-file-ignores` entry with a comment over a scattered `# noqa`.

## Architecture

- **`doonroom_db/__init__.py`** -- package version, read from the installed
  distribution metadata (`0.0.0` when running from a source tree with no tags).
- **`doonroom_db/download.py`** -- `Download` fetches `<listing>?p=N` for
  N = 0, 2, 3, ... (the blog serves `?p=1` as the same page as `?p=0`) until a
  page has no `BlogPosting` article, and saves each one under `./<category>/`.
- **`doonroom_db/parser.py`** -- `Parser` turns one saved listing page into
  `DatasDict` rows. Affiliate links are rewritten into product links, and the
  rating comes from the `■□` bar (`99` when there is none).
- **`doonroom_db/database.py`** -- `DoonDatabase` creates the tables and
  bulk-inserts the rows. SQL errors are printed and the build carries on, so an
  existing `doonroom.db` only reports "table already exists" and gets the rows
  appended.
- **`doonroom_db/progress.py`** -- the progress lines of `Download` and
  `Parser`. They overwrite each other on a terminal; anywhere else, such as
  the `data.yml` log, each one gets its own line and is flushed at once.
- **`doonroom_db/cli.py`** -- argparse entry point (`ddb`). It asks
  `Download pages? >>` on stdin, and `data.yml` answers with
  `printf 'y\n' | ddb`, so keep that prompt. `main()` takes an optional
  argument list so the tests can drive it without touching `sys.argv`.
- **`doonroom_db/__main__.py`** -- makes `python -m doonroom_db` work.
- **`scripts/sqlite_mysql_conv.py`** -- turns `sqlite3 .dump` output into MySQL SQL.

## Versioning and releases

Versions come from git tags via `uv-dynamic-versioning`; nothing in the repo hard-codes one.
`v0.0.0` is not a version: it is the database snapshot release of `data.yml`,
and its tag sits on the root commit so that it is never the nearest `v*` tag
(on `master` it would make every build `0.0.0`). `data.yml` creates it with
`GITHUB_TOKEN`, and `release.yml` skips it; never put it on `master`. The
`week*` and `month*` tags belong to the old dated database releases.
Pushing a `v*.*.*` tag runs `release.yml`, which creates the GitHub release and then publishes to
PyPI and GHCR.

## Testing conventions

Tests live in `tests/` and mirror the module split 1:1. `tests/**` has its own
`lint.per-file-ignores` block, so assertions and missing annotations are fine there.

Nothing in the suite touches the network. `tests/conftest.py` holds synthetic
markup shaped like a category listing; do not commit pages scraped from the blog
(see the data note in `LICENSE.txt`).
