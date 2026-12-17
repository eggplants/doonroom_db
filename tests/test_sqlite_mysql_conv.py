from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "sqlite_mysql_conv.py"


def convert(dump):
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=dump,
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    ).stdout


def test_turns_a_sqlite_dump_into_mysql():
    dump = """\
PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;
CREATE TABLE "page" (page_id integer, title text);
INSERT INTO "page" VALUES(1,'a "quoted" title');
COMMIT;
"""

    assert convert(dump).splitlines() == [
        "SET sql_mode='NO_BACKSLASH_ESCAPES';",
        "CREATE TABLE `page` (page_id integer, title text);",
        """INSERT INTO `page` VALUES(1,'a "quoted" title');""",
    ]
