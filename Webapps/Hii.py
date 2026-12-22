import sqlite3

conn = sqlite3.connect('../Usecases/Hotel.db')

tables = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table'
""").fetchall()

for table in tables:
    print(table[0])

conn.close()
conn = sqlite3.connect('../Usecases/Hotel.db')

tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

for table in tables:
    print("\nTable:", table[0])
    print(conn.execute(
        f"PRAGMA table_info('{table[0]}')"
    ).fetchall())

conn.close()
