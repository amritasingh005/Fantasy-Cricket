"""SQLite data access layer for the Fantasy Cricket application."""

import sqlite3
from typing import Any, Dict, List, Optional, Tuple

from scoring import UI_TO_DB_CATEGORY
from setup_db import DEFAULT_DB_PATH, initialize_database


class DatabaseError(Exception):
    """Raised when a database operation fails."""


class FantasyCricketDB:
    """Encapsulates all SQLite queries for players, matches, and teams."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        initialize_database(self.db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def get_players_by_category(self, ui_category: str) -> List[str]:
        """Return all player names belonging to the given UI category."""
        db_category = UI_TO_DB_CATEGORY.get(ui_category, ui_category)
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT player FROM stats WHERE ctg = ? ORDER BY rowid",
                    (db_category,),
                ).fetchall()
                return [str(row["player"]) for row in rows]
        except sqlite3.Error as exc:
            raise DatabaseError(
                f"Failed to fetch players for category {ui_category}: {exc}"
            ) from exc

    def get_player_info(self, player_name: str) -> Optional[Tuple[int, str]]:
        """Return (value, db_category) for a player, or None if not found."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT value, ctg FROM stats WHERE player = ?",
                    (player_name,),
                ).fetchone()
                if row is None:
                    return None
                return int(row["value"]), str(row["ctg"])
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to fetch info for player {player_name}: {exc}") from exc

    def get_player_details(self, player_name: str) -> Optional[Dict[str, Any]]:
        """Return full career demo statistics row for a player, or None if not found."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    'SELECT player, matches, runs, "100s", "50s", value, ctg '
                    "FROM stats WHERE player = ?",
                    (player_name,),
                ).fetchone()
                if row is None:
                    return None
                return dict(row)
        except sqlite3.Error as exc:
            raise DatabaseError(
                f"Failed to fetch detailed stats for player {player_name}: {exc}"
            ) from exc

    def get_all_players(self) -> List[Dict[str, Any]]:
        """Return all players and their demo career stats ordered by insertion."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    'SELECT player, matches, runs, "100s", "50s", value, ctg '
                    "FROM stats ORDER BY rowid"
                ).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load all players: {exc}") from exc

    def get_all_player_stats_map(self) -> Dict[str, Tuple[int, str]]:
        """Return a mapping of player_name -> (value, db_category) for all players."""
        try:
            with self._connect() as conn:
                rows = conn.execute("SELECT player, value, ctg FROM stats").fetchall()
                return {str(row["player"]): (int(row["value"]), str(row["ctg"])) for row in rows}
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load player stats: {exc}") from exc

    def save_team(self, team_name: str, players: List[str], total_value: int) -> None:
        """Insert or update a saved fantasy team in the teams table."""
        cleaned_name = team_name.strip()
        if not cleaned_name:
            raise DatabaseError("Team name cannot be empty.")
        if len(set(players)) != len(players):
            raise DatabaseError("Cannot save a team with duplicate players.")

        players_csv = ",".join(players)
        try:
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO teams (name, players, value)
                    VALUES (?, ?, ?)
                    ON CONFLICT(name) DO UPDATE SET
                        players = excluded.players,
                        value = excluded.value
                    """,
                    (cleaned_name, players_csv, int(total_value)),
                )
                conn.commit()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to save team '{cleaned_name}': {exc}") from exc

    def get_team_names(self) -> List[str]:
        """Return all saved team names."""
        try:
            with self._connect() as conn:
                rows = conn.execute("SELECT name FROM teams ORDER BY name").fetchall()
                return [str(row["name"]) for row in rows]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to fetch saved teams: {exc}") from exc

    def get_saved_teams_summary(self) -> List[Tuple[str, int, int]]:
        """Return list of (team_name, player_count, total_value) for all saved teams."""
        try:
            with self._connect() as conn:
                rows = conn.execute("SELECT name, players, value FROM teams ORDER BY name").fetchall()
                summaries: List[Tuple[str, int, int]] = []
                for row in rows:
                    players = [p.strip() for p in str(row["players"]).split(",") if p.strip()]
                    summaries.append((str(row["name"]), len(players), int(row["value"])))
                return summaries
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to fetch saved team summaries: {exc}") from exc

    def get_team(self, team_name: str) -> Optional[Tuple[List[str], int]]:
        """Return (players_list, total_value) for a saved team, or None."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT players, value FROM teams WHERE name = ?",
                    (team_name,),
                ).fetchone()
                if row is None:
                    return None
                players = [p.strip() for p in str(row["players"]).split(",") if p.strip()]
                return players, int(row["value"])
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load team '{team_name}': {exc}") from exc

    def get_available_matches(self) -> List[str]:
        """Return distinct match names stored in the match table."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT DISTINCT match_name FROM match ORDER BY rowid"
                ).fetchall()
                return [str(row["match_name"]) for row in rows]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to fetch available matches: {exc}") from exc

    def get_match_stats_for_players(
        self, players: List[str], match_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Fetch match performance rows for the given list of players, preserving order."""
        if not players:
            return []
        try:
            with self._connect() as conn:
                target_match = match_name
                if not target_match:
                    first_row = conn.execute(
                        "SELECT match_name FROM match ORDER BY rowid LIMIT 1"
                    ).fetchone()
                    if first_row is None:
                        return []
                    target_match = str(first_row["match_name"])

                placeholders = ",".join("?" for _ in players)
                params: List[Any] = [target_match, *players]
                rows = conn.execute(
                    f"SELECT * FROM match WHERE match_name = ? AND player IN ({placeholders})",
                    params,
                ).fetchall()
                row_by_player = {str(row["player"]): dict(row) for row in rows}
                return [row_by_player[p] for p in players if p in row_by_player]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to fetch match statistics: {exc}") from exc
