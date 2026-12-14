"""Player management helpers and demo statistics formatting."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from db_manager import FantasyCricketDB
from scoring import CATEGORY_DISPLAY_NAMES, DB_TO_UI_CATEGORY


@dataclass(frozen=True)
class PlayerProfile:
    """Represents a player's demonstration career profile from the stats table."""

    name: str
    matches: int
    runs: int
    centuries: int
    half_centuries: int
    value: int
    db_category: str

    @property
    def ui_category(self) -> str:
        """Return UI category code (BAT, BOW, AR, WK)."""
        return DB_TO_UI_CATEGORY.get(self.db_category, self.db_category)

    @property
    def category_label(self) -> str:
        """Return human-readable category label."""
        return CATEGORY_DISPLAY_NAMES.get(self.ui_category, self.ui_category)

    def format_demo_summary(self) -> str:
        """Return a clearly labelled demonstration statistics summary string."""
        return (
            f"Category: {self.category_label} ({self.ui_category})  |  "
            f"Value: {self.value} pts\n"
            f"Demo Stats: {self.matches} Matches  •  {self.runs} Runs  •  "
            f"{self.centuries}x 100s  •  {self.half_centuries}x 50s"
        )


class PlayerManager:
    """Provides player lookup, filtering, and demonstration statistics helpers."""

    def __init__(self, db: FantasyCricketDB) -> None:
        self.db = db

    def get_available_players(
        self, ui_category: str, selected_players: List[str]
    ) -> List[PlayerProfile]:
        """Return unselected PlayerProfiles belonging to the specified category."""
        names = self.db.get_players_by_category(ui_category)
        selected_set = set(selected_players)
        profiles: List[PlayerProfile] = []
        for name in names:
            if name in selected_set:
                continue
            details = self.db.get_player_details(name)
            if details is not None:
                profiles.append(self._row_to_profile(details))
        return profiles

    def get_profile(self, player_name: str) -> Optional[PlayerProfile]:
        """Return a PlayerProfile for the given player name, or None."""
        details = self.db.get_player_details(player_name)
        if details is None:
            return None
        return self._row_to_profile(details)

    def get_all_profiles(self) -> List[PlayerProfile]:
        """Return PlayerProfiles for all players in the database."""
        return [self._row_to_profile(row) for row in self.db.get_all_players()]

    @staticmethod
    def _row_to_profile(row: Dict[str, Any]) -> PlayerProfile:
        return PlayerProfile(
            name=str(row["player"]),
            matches=int(row["matches"]),
            runs=int(row["runs"]),
            centuries=int(row["100s"]),
            half_centuries=int(row["50s"]),
            value=int(row["value"]),
            db_category=str(row["ctg"]),
        )
