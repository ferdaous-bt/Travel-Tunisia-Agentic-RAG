import sqlite3
import re
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'tourisme.db'
SCHEMA = (ROOT / 'schema.sql').read_text()

def create(path=DB):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA)
        db.executescript((ROOT / 'seed.sql').read_text())
        assert not db.execute('PRAGMA foreign_key_check').fetchall()

def authorize(op, table, column, database, trigger):
    if op == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if op == sqlite3.SQLITE_READ and table in {'destinations','hotels','activites'}:
        return sqlite3.SQLITE_OK
    if op == sqlite3.SQLITE_FUNCTION and column in {'count','min','max','sum','avg','round','like','lower','upper'}:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY

def query(sql):
    if len(sql)>1500 or not re.match(r'(?i)^select\b',sql.strip()):
        raise ValueError('Seul SELECT est autorisé')
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        db.set_authorizer(authorize)
        db.set_progress_handler(lambda: 1, 100000)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 50000)
        cur=db.execute(sql)
        return [dict(zip([c[0] for c in cur.description],row)) for row in cur.fetchmany(25)]

if __name__ == '__main__':
    create()
