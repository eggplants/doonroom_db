from __future__ import annotations

import sys
from pathlib import Path
from sqlite3 import Error, connect
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .parser import DatasDict


class DoonDatabase:
    def __init__(self, db_filepath: str) -> None:
        """Init."""
        self.db_filepath = db_filepath
        # Every issued SQL statement is appended here; each run starts it afresh.
        self.log = Path("log")
        self.log.write_text("", encoding="utf-8")
        self.init_database()

    def init_database(self) -> None:
        """Create a db file and tables if not exists."""
        connect(self.db_filepath).close()
        self.create_tables()

    def connect_db(self, sql: str, params: list[tuple[Any, ...]] | None = None) -> None:
        """Connect to the database and execute the SQL.

        Args:
            sql: The statement to run.
            params: Run the statement once per tuple with `executemany`. Without it,
                the statement runs once with `execute`.
        """
        conn = None
        try:
            with self.log.open("a", encoding="utf-8") as log:
                conn = connect(self.db_filepath)
                conn.set_trace_callback(lambda statement: log.write(f"{statement}\n"))

                c = conn.cursor()
                if params is None:
                    c.execute(sql)
                else:
                    c.executemany(sql, params)

                conn.commit()
        except Error as e:
            print(e)
            print(params, file=sys.stderr)
        finally:
            if conn:
                conn.close()

    def __create_table(self, schema: str) -> None:
        self.connect_db("create table " + schema)

    def create_tables(self) -> None:
        """Create the tables."""
        self.__create_table(
            """page (
                    page_id integer,
                    article_link text,
                    post_date integer,
                    title text,
                    body text,
                    rating integer,
                    category text,
                    type text
                ) """,
        )
        self.__create_table(
            """link (
                    page_id integer,
                    buy_link text,
                    type text
                ) """,
        )
        self.__create_table(
            """tag (
                    page_id integer,
                    tag text
                ) """,
        )
        self.__create_table(
            """play (
                    page_id integer,
                    play text
                ) """,
        )

    @staticmethod
    def __categorize_link(link: str) -> str:
        if "dlsite" in link:
            return "dlsite"
        if "dmm" in link:
            return "dmm"
        return "other"

    def push(self, datas: list[DatasDict]) -> None:
        """Insert data to the database."""
        page_data, link_data, tag_data, play_data = [], [], [], []
        for data in datas:
            page_data.append(
                (
                    data["page_id"],
                    data["article_link"],
                    data["post_date"],
                    data["title"],
                    data["body"],
                    data["rating"],
                    data["category"],
                    data["type"],
                ),
            )
            link_data.extend([(data["page_id"], link, self.__categorize_link(link)) for link in data["buy_links"]])
            tag_data.extend([(data["page_id"], tag) for tag in data["tags"]])
            play_data.extend([(data["page_id"], play) for play in data["plays"]])

        self.connect_db("insert into page values (?,?,?,?,?,?,?,?)", page_data)
        self.connect_db("insert into link values (?,?,?)", link_data)
        self.connect_db("insert into tag values (?,?)", tag_data)
        self.connect_db("insert into play values (?,?)", play_data)
