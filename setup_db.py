"""Database initialization script for the Fantasy Cricket application.

Creates `fantasy_cricket.db` with the three required tables (`match`, `stats`,
and `teams`) and populates `match` and `stats` with clearly labelled
demonstration data for 18 Indian cricket players across 3 demo matches.
"""

import os
import sqlite3

DB_FILENAME = "fantasy_cricket.db"
DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_FILENAME)

DEMO_MATCHES = (
    "Match 1 (Demo)",
    "Match 2 (Demo)",
    "Match 3 (Demo)",
)

# Clearly labelled sample/demo career statistics for demonstration purposes only.
STATS_ROWS = [
    # (player, matches, runs, 100s, 50s, value, ctg)
    # BATSMEN (BAT)
    ("Virat Kohli", 290, 13800, 50, 72, 110, "BAT"),
    ("Rohit Sharma", 260, 10700, 31, 55, 105, "BAT"),
    ("Shubman Gill", 48, 2320, 6, 13, 95, "BAT"),
    ("Suryakumar Yadav", 75, 2540, 4, 20, 95, "BAT"),
    ("Yashasvi Jaiswal", 32, 1680, 3, 10, 85, "BAT"),
    # BOWLERS (BWL)
    ("Jasprit Bumrah", 90, 115, 0, 0, 110, "BWL"),
    ("Mohammed Shami", 101, 220, 0, 0, 95, "BWL"),
    ("Mohammed Siraj", 44, 58, 0, 0, 85, "BWL"),
    ("Kuldeep Yadav", 106, 210, 0, 0, 90, "BWL"),
    ("Arshdeep Singh", 58, 72, 0, 0, 80, "BWL"),
    # ALL-ROUNDERS (AR)
    ("Hardik Pandya", 102, 1850, 0, 11, 100, "AR"),
    ("Ravindra Jadeja", 197, 2750, 0, 13, 100, "AR"),
    ("Axar Patel", 62, 690, 0, 2, 85, "AR"),
    ("Washington Sundar", 52, 540, 0, 2, 75, "AR"),
    # WICKETKEEPERS (WK)
    ("Rishabh Pant", 68, 2250, 3, 12, 100, "WK"),
    ("KL Rahul", 78, 2850, 7, 18, 95, "WK"),
    ("Sanju Samson", 48, 1240, 2, 7, 85, "WK"),
    ("Ishan Kishan", 54, 1490, 1, 10, 80, "WK"),
]

# Clearly labelled sample/demo match scorecards across 3 demo matches.
MATCH_ROWS = [
    # (match_name, player, scored, faced, fours, sixes, bowled, maiden, given, wkts, catches, stumping, ro)
    # --- Match 1 (Demo) ---
    ("Match 1 (Demo)", "Virat Kohli", 104, 92, 9, 2, 0, 0, 0, 0, 1, 0, 1),
    ("Match 1 (Demo)", "Rohit Sharma", 68, 52, 7, 3, 0, 0, 0, 0, 1, 0, 0),
    ("Match 1 (Demo)", "Shubman Gill", 45, 48, 5, 1, 0, 0, 0, 0, 1, 0, 0),
    ("Match 1 (Demo)", "Suryakumar Yadav", 58, 34, 6, 3, 0, 0, 0, 0, 1, 0, 0),
    ("Match 1 (Demo)", "Yashasvi Jaiswal", 36, 28, 5, 1, 0, 0, 0, 0, 0, 0, 0),
    ("Match 1 (Demo)", "Jasprit Bumrah", 4, 5, 0, 0, 60, 2, 32, 3, 0, 0, 0),
    ("Match 1 (Demo)", "Mohammed Shami", 2, 4, 0, 0, 60, 1, 44, 5, 0, 0, 0),
    ("Match 1 (Demo)", "Mohammed Siraj", 0, 2, 0, 0, 48, 1, 30, 2, 1, 0, 0),
    ("Match 1 (Demo)", "Kuldeep Yadav", 6, 8, 1, 0, 60, 0, 34, 3, 0, 0, 0),
    ("Match 1 (Demo)", "Arshdeep Singh", 1, 2, 0, 0, 54, 0, 40, 2, 1, 0, 0),
    ("Match 1 (Demo)", "Hardik Pandya", 44, 30, 3, 3, 36, 0, 24, 1, 1, 0, 0),
    ("Match 1 (Demo)", "Ravindra Jadeja", 28, 22, 2, 1, 60, 2, 33, 2, 1, 0, 1),
    ("Match 1 (Demo)", "Axar Patel", 19, 14, 2, 1, 48, 1, 26, 2, 0, 0, 0),
    ("Match 1 (Demo)", "Washington Sundar", 22, 20, 2, 0, 48, 1, 28, 1, 1, 0, 0),
    ("Match 1 (Demo)", "Rishabh Pant", 62, 44, 6, 3, 0, 0, 0, 0, 2, 1, 0),
    ("Match 1 (Demo)", "KL Rahul", 51, 46, 5, 1, 0, 0, 0, 0, 2, 0, 0),
    ("Match 1 (Demo)", "Sanju Samson", 38, 29, 4, 2, 0, 0, 0, 0, 1, 1, 0),
    ("Match 1 (Demo)", "Ishan Kishan", 27, 21, 4, 1, 0, 0, 0, 0, 2, 0, 0),

    # --- Match 2 (Demo) ---
    ("Match 2 (Demo)", "Virat Kohli", 54, 58, 5, 0, 0, 0, 0, 0, 2, 0, 0),
    ("Match 2 (Demo)", "Rohit Sharma", 112, 86, 11, 5, 0, 0, 0, 0, 0, 0, 0),
    ("Match 2 (Demo)", "Shubman Gill", 76, 68, 8, 2, 0, 0, 0, 0, 1, 0, 0),
    ("Match 2 (Demo)", "Suryakumar Yadav", 29, 20, 3, 2, 0, 0, 0, 0, 2, 0, 0),
    ("Match 2 (Demo)", "Yashasvi Jaiswal", 64, 48, 8, 2, 0, 0, 0, 0, 1, 0, 0),
    ("Match 2 (Demo)", "Jasprit Bumrah", 8, 6, 1, 0, 60, 3, 18, 4, 1, 0, 0),
    ("Match 2 (Demo)", "Mohammed Shami", 0, 1, 0, 0, 54, 1, 36, 2, 0, 0, 0),
    ("Match 2 (Demo)", "Mohammed Siraj", 5, 7, 1, 0, 60, 1, 41, 3, 0, 0, 0),
    ("Match 2 (Demo)", "Kuldeep Yadav", 11, 15, 1, 0, 60, 1, 29, 4, 1, 0, 0),
    ("Match 2 (Demo)", "Arshdeep Singh", 3, 4, 0, 0, 48, 0, 34, 3, 0, 0, 0),
    ("Match 2 (Demo)", "Hardik Pandya", 55, 36, 4, 4, 42, 0, 29, 2, 1, 0, 0),
    ("Match 2 (Demo)", "Ravindra Jadeja", 37, 29, 3, 1, 60, 1, 35, 3, 2, 0, 0),
    ("Match 2 (Demo)", "Axar Patel", 31, 24, 3, 1, 54, 2, 24, 2, 1, 0, 0),
    ("Match 2 (Demo)", "Washington Sundar", 14, 18, 1, 0, 42, 0, 26, 2, 0, 0, 0),
    ("Match 2 (Demo)", "Rishabh Pant", 41, 30, 4, 2, 0, 0, 0, 0, 3, 1, 0),
    ("Match 2 (Demo)", "KL Rahul", 78, 66, 7, 2, 0, 0, 0, 0, 1, 0, 1),
    ("Match 2 (Demo)", "Sanju Samson", 52, 38, 5, 2, 0, 0, 0, 0, 2, 0, 0),
    ("Match 2 (Demo)", "Ishan Kishan", 18, 16, 2, 1, 0, 0, 0, 0, 1, 1, 0),

    # --- Match 3 (Demo) ---
    ("Match 3 (Demo)", "Virat Kohli", 82, 74, 7, 2, 0, 0, 0, 0, 1, 0, 0),
    ("Match 3 (Demo)", "Rohit Sharma", 34, 28, 4, 2, 0, 0, 0, 0, 1, 0, 1),
    ("Match 3 (Demo)", "Shubman Gill", 101, 95, 10, 2, 0, 0, 0, 0, 0, 0, 0),
    ("Match 3 (Demo)", "Suryakumar Yadav", 71, 41, 7, 4, 0, 0, 0, 0, 1, 0, 0),
    ("Match 3 (Demo)", "Yashasvi Jaiswal", 50, 42, 6, 1, 0, 0, 0, 0, 2, 0, 0),
    ("Match 3 (Demo)", "Jasprit Bumrah", 2, 3, 0, 0, 60, 2, 25, 5, 0, 0, 1),
    ("Match 3 (Demo)", "Mohammed Shami", 6, 8, 1, 0, 54, 0, 38, 3, 1, 0, 0),
    ("Match 3 (Demo)", "Mohammed Siraj", 1, 3, 0, 0, 48, 2, 22, 3, 0, 0, 0),
    ("Match 3 (Demo)", "Kuldeep Yadav", 4, 6, 0, 0, 60, 0, 42, 2, 1, 0, 0),
    ("Match 3 (Demo)", "Arshdeep Singh", 0, 1, 0, 0, 60, 1, 31, 4, 0, 0, 0),
    ("Match 3 (Demo)", "Hardik Pandya", 26, 19, 2, 2, 48, 0, 33, 3, 2, 0, 0),
    ("Match 3 (Demo)", "Ravindra Jadeja", 49, 38, 4, 2, 60, 2, 30, 1, 1, 0, 0),
    ("Match 3 (Demo)", "Axar Patel", 24, 18, 2, 1, 48, 1, 19, 3, 1, 0, 0),
    ("Match 3 (Demo)", "Washington Sundar", 35, 31, 3, 1, 54, 1, 27, 2, 0, 0, 0),
    ("Match 3 (Demo)", "Rishabh Pant", 88, 60, 8, 5, 0, 0, 0, 0, 1, 0, 0),
    ("Match 3 (Demo)", "KL Rahul", 33, 39, 3, 0, 0, 0, 0, 0, 2, 1, 0),
    ("Match 3 (Demo)", "Sanju Samson", 67, 45, 6, 3, 0, 0, 0, 0, 1, 0, 0),
    ("Match 3 (Demo)", "Ishan Kishan", 46, 34, 5, 2, 0, 0, 0, 0, 1, 0, 1),
]


def _migrate_legacy_schema_if_needed(cursor: sqlite3.Cursor) -> None:
    """Safely upgrade older match/stats tables without deleting existing teams."""
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='match'")
    if cursor.fetchone() is not None:
        match_cols = [row[1] for row in cursor.execute("PRAGMA table_info(match)").fetchall()]
        if "match_name" not in match_cols:
            cursor.execute("ALTER TABLE match RENAME TO match_legacy")
            cursor.execute(
                """
                CREATE TABLE match (
                    match_name TEXT NOT NULL DEFAULT 'Match 1 (Demo)',
                    player TEXT NOT NULL,
                    scored INTEGER NOT NULL,
                    faced INTEGER NOT NULL,
                    fours INTEGER NOT NULL,
                    sixes INTEGER NOT NULL,
                    bowled INTEGER NOT NULL,
                    maiden INTEGER NOT NULL,
                    given INTEGER NOT NULL,
                    wkts INTEGER NOT NULL,
                    catches INTEGER NOT NULL,
                    stumping INTEGER NOT NULL,
                    ro INTEGER NOT NULL,
                    PRIMARY KEY (match_name, player)
                )
                """
            )
            cursor.execute(
                """
                INSERT INTO match (
                    match_name, player, scored, faced, fours, sixes,
                    bowled, maiden, given, wkts, catches, stumping, ro
                )
                SELECT
                    'Match 1 (Demo)', player, scored, faced, fours, sixes,
                    bowled, maiden, given, wkts, catches, stumping, ro
                FROM match_legacy
                """
            )
            cursor.execute("DROP TABLE match_legacy")

    # If the database only has the old 15-player placeholder seed and zero user teams,
    # replace the legacy seed with the 18 Indian players dataset.
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='teams'")
    has_teams_table = cursor.fetchone() is not None
    team_count = 0
    if has_teams_table:
        team_count = cursor.execute("SELECT COUNT(*) FROM teams").fetchone()[0]

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='stats'")
    if cursor.fetchone() is not None and team_count == 0:
        has_virat = cursor.execute(
            "SELECT 1 FROM stats WHERE player = 'Virat Kohli'"
        ).fetchone()
        has_legacy_kohli = cursor.execute(
            "SELECT 1 FROM stats WHERE player = 'Kohli'"
        ).fetchone()
        if not has_virat and has_legacy_kohli:
            cursor.execute("DELETE FROM stats")
            cursor.execute("DELETE FROM match")


def initialize_database(db_path: str = DEFAULT_DB_PATH, overwrite: bool = False) -> None:
    """Create the SQLite database tables and seed initial player and match data.

    Existing user-created teams and database records are preserved on normal startup.
    """
    if overwrite and os.path.exists(db_path):
        os.remove(db_path)

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        _migrate_legacy_schema_if_needed(cursor)

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS match (
                match_name TEXT NOT NULL DEFAULT 'Match 1 (Demo)',
                player TEXT NOT NULL,
                scored INTEGER NOT NULL,
                faced INTEGER NOT NULL,
                fours INTEGER NOT NULL,
                sixes INTEGER NOT NULL,
                bowled INTEGER NOT NULL,
                maiden INTEGER NOT NULL,
                given INTEGER NOT NULL,
                wkts INTEGER NOT NULL,
                catches INTEGER NOT NULL,
                stumping INTEGER NOT NULL,
                ro INTEGER NOT NULL,
                PRIMARY KEY (match_name, player)
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS stats (
                player TEXT PRIMARY KEY,
                matches INTEGER NOT NULL,
                runs INTEGER NOT NULL,
                "100s" INTEGER NOT NULL,
                "50s" INTEGER NOT NULL,
                value INTEGER NOT NULL,
                ctg TEXT NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS teams (
                name TEXT PRIMARY KEY,
                players TEXT NOT NULL,
                value INTEGER NOT NULL
            )
            """
        )

        cursor.executemany(
            """
            INSERT OR IGNORE INTO match (
                match_name, player, scored, faced, fours, sixes,
                bowled, maiden, given, wkts, catches, stumping, ro
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            MATCH_ROWS,
        )

        cursor.executemany(
            """
            INSERT OR IGNORE INTO stats (
                player, matches, runs, "100s", "50s", value, ctg
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            STATS_ROWS,
        )

        conn.commit()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized at: {DEFAULT_DB_PATH}")
