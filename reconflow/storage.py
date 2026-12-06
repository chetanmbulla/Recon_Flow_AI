import sqlite3
import pandas as pd
DB="reconflow_poc.db"
def init_db():
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS import_runs(
        id INTEGER PRIMARY KEY AUTOINCREMENT, imported_at TEXT DEFAULT CURRENT_TIMESTAMP,
        dataset_name TEXT NOT NULL, row_count INTEGER NOT NULL)""")
def record_import(name, count):
    init_db()
    with sqlite3.connect(DB) as c:
        c.execute("INSERT INTO import_runs(dataset_name,row_count) VALUES (?,?)",(name,int(count)))
def history():
    init_db()
    with sqlite3.connect(DB) as c:
        return pd.read_sql_query("SELECT * FROM import_runs ORDER BY id DESC",c)
