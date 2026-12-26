import sqlite3

connection = sqlite3.connect("database/campusconnect.db")

tables = [
    "lecturer_reviews",
    "reviewed_teams",
    "reviewed_team_members",
    "reviewed_evaluations"
]

print("LECTURER REVIEW TABLES:")

for table in tables:
    result = connection.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    print(f"\n{table}:")
    for column in result:
        print("-", column[1], column[2])

connection.close()