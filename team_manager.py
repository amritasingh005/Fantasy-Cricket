"""Team state management and validation helpers for Fantasy Cricket."""

from typing import Dict, List, Optional, Tuple

from db_manager import FantasyCricketDB
from scoring import (
    DB_TO_UI_CATEGORY,
    MAX_POINTS,
    validate_player_addition,
    validate_team_for_evaluation,
    validate_team_for_save,
)


class TeamManager:
    """Manages active fantasy team state, budget tracking, and persistence."""

    def __init__(self, db: FantasyCricketDB) -> None:
        self.db = db
        self.team_name: str = ""
        self.selected_players: List[str] = []
        self.category_counts: Dict[str, int] = {"BAT": 0, "BOW": 0, "AR": 0, "WK": 0}
        self.points_available: int = MAX_POINTS
        self.points_used: int = 0

    def reset(self, team_name: str = "") -> None:
        """Reset active team state for a new or newly loaded team."""
        self.team_name = team_name.strip()
        self.selected_players = []
        self.category_counts = {"BAT": 0, "BOW": 0, "AR": 0, "WK": 0}
        self.points_available = MAX_POINTS
        self.points_used = 0

    def add_player(self, player_name: str) -> Tuple[bool, str]:
        """Attempt to add a player to the active team. Returns (success, message_or_ui_ctg)."""
        info = self.db.get_player_info(player_name)
        if info is None:
            return False, f"No stats found for '{player_name}'."

        player_value, db_category = info
        error_msg = validate_player_addition(
            player_name=player_name,
            player_category=db_category,
            player_value=player_value,
            selected_players=self.selected_players,
            category_counts=self.category_counts,
            points_available=self.points_available,
        )
        if error_msg:
            return False, error_msg

        self.selected_players.append(player_name)
        ui_category = DB_TO_UI_CATEGORY.get(db_category, db_category)
        if ui_category in self.category_counts:
            self.category_counts[ui_category] += 1

        self.points_available -= player_value
        self.points_used += player_value
        return True, ui_category

    def remove_player(self, player_name: str) -> Tuple[bool, Optional[str]]:
        """Remove a player from the active team and refund points. Returns (removed, ui_ctg)."""
        if player_name not in self.selected_players:
            return False, None

        info = self.db.get_player_info(player_name)
        self.selected_players.remove(player_name)

        ui_category: Optional[str] = None
        if info is not None:
            player_value, db_category = info
            ui_category = DB_TO_UI_CATEGORY.get(db_category, db_category)
            if ui_category in self.category_counts and self.category_counts[ui_category] > 0:
                self.category_counts[ui_category] -= 1
            self.points_available += player_value
            self.points_used -= player_value

        return True, ui_category

    def save_active_team(self) -> Optional[str]:
        """Validate and persist the active team. Returns error message or None on success."""
        error_msg = validate_team_for_save(
            team_name=self.team_name,
            selected_players=self.selected_players,
            category_counts=self.category_counts,
            total_points=self.points_used,
        )
        if error_msg:
            return error_msg

        self.db.save_team(self.team_name, self.selected_players, self.points_used)
        return None

    def load_team(self, team_name: str) -> bool:
        """Load a saved team from the database into the active state."""
        team_data = self.db.get_team(team_name)
        if team_data is None:
            return False

        players, saved_value = team_data
        stats_map = self.db.get_all_player_stats_map()
        self.reset(team_name)

        computed_value = 0
        for player in players:
            self.selected_players.append(player)
            if player in stats_map:
                value, db_ctg = stats_map[player]
                ui_ctg = DB_TO_UI_CATEGORY.get(db_ctg, db_ctg)
                if ui_ctg in self.category_counts:
                    self.category_counts[ui_ctg] += 1
                computed_value += value

        self.points_used = computed_value if computed_value > 0 else saved_value
        self.points_available = MAX_POINTS - self.points_used
        return True

    def validate_saved_team_for_evaluation(self, team_name: str) -> Optional[str]:
        """Validate a saved team in the database before evaluating its match score."""
        team_data = self.db.get_team(team_name)
        if team_data is None:
            return f"Team '{team_name}' was not found."

        players, saved_value = team_data
        stats_map = self.db.get_all_player_stats_map()
        counts: Dict[str, int] = {"BAT": 0, "BOW": 0, "AR": 0, "WK": 0}
        computed_value = 0
        missing_players: List[str] = []

        for player in players:
            if player not in stats_map:
                missing_players.append(player)
                continue
            value, db_ctg = stats_map[player]
            ui_ctg = DB_TO_UI_CATEGORY.get(db_ctg, db_ctg)
            if ui_ctg in counts:
                counts[ui_ctg] += 1
            computed_value += value

        if missing_players:
            return (
                "Cannot evaluate team because these players are missing from stats: "
                + ", ".join(missing_players)
            )

        effective_value = computed_value if computed_value > 0 else saved_value
        return validate_team_for_evaluation(
            team_name=team_name,
            selected_players=players,
            category_counts=counts,
            total_points=effective_value,
        )
