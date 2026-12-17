# doonroom_db

[![PyPI](
  <https://img.shields.io/pypi/v/doonroom-db?color=blue>
  )](
  <https://pypi.org/project/doonroom-db/>
) [![CI](
  <https://github.com/eggplants/doonroom_db/actions/workflows/ci.yml/badge.svg>
  )](
  <https://github.com/eggplants/doonroom_db/actions/workflows/ci.yml>
) [![data](
  <https://github.com/eggplants/doonroom_db/actions/workflows/data.yml/badge.svg>
  )](
  <https://github.com/eggplants/doonroom_db/actions/workflows/data.yml>
)

[![ghcr size](
  <https://ghcr-badge.egpl.dev/eggplants/doonroom_db/size>
)](
  <https://github.com/eggplants/doonroom_db/pkgs/container/doonroom_db>
)

- A Building Tool for [同人音声の部屋] Unofficial DB
- Separate table for each category in DB
  - [同人音声] (Dojin Voice) and [催眠音声] (Hypno Voice)

[同人音声の部屋]: http://doonroom.blog.jp/
[同人音声]: http://doonroom.blog.jp/archives/cat_966405.html
[催眠音声]: http://doonroom.blog.jp/archives/cat_966995.html

## Database

[`data.yml`][data] rebuilds the database on the 1st of every month and replaces
the files attached to the [`v0.0.0`][snapshot] release:

- [`doonroom.db.zip`][db]: the SQLite3 database
- [`doonroom_my.sql.zip`][sql]: the same data as a MySQL dump

```bash
gh release download v0.0.0 --repo eggplants/doonroom_db --pattern doonroom.db.zip
```

[data]: https://github.com/eggplants/doonroom_db/actions/workflows/data.yml
[snapshot]: https://github.com/eggplants/doonroom_db/releases/tag/v0.0.0
[db]: https://github.com/eggplants/doonroom_db/releases/download/v0.0.0/doonroom.db.zip
[sql]: https://github.com/eggplants/doonroom_db/releases/download/v0.0.0/doonroom_my.sql.zip

## Installation

```bash
# mise via pipx
mise use -g pipx:doonroom-db

# pipx
pipx install doonroom-db

# pip
pip install doonroom-db
```

### Docker

```bash
docker pull ghcr.io/eggplants/doonroom_db

docker run --rm -it -v "$PWD:/work" -w /work ghcr.io/eggplants/doonroom_db
```

## Build DB

`ddb` writes the downloaded pages to `./dojin` and `./hypno`, and the database
to `./doonroom.db`.

```shellsession
$ ddb
Download pages? >> y
...
```

## Log

`log`: issued sql statements are written

## SQL Schema (SQLite3)

```sql
create table page (
  page_id integer,
  article_link text,
  post_date integer, -- unix time
  title text,
  body text,
  rating integer, -- `99` when the page is unrated
  category text,
  type text -- [dojin|hypno]
);
create table link (
  page_id integer,
  buy_link text,
  type text -- [dlsite|dmm|other]
);
create table tag (
  page_id integer,
  tag text
);
create table play (
  page_id integer,
  play text
);
```

## License

[MIT License](
  <https://github.com/eggplants/doonroom_db/blob/master/LICENSE.txt>
)
