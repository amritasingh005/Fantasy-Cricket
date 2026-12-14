"""Scoring rules and team validation logic for Fantasy Cricket."""

from typing import Dict, Iterable, List, Optional, Tuple

MAX_TEAM_SIZE = 11
MAX_POINTS = 1000
MIN_WICKET_KEEPERS = 1
MAX_WICKET_KEEPERS = 1
MIN_BATSMEN = 1
MIN_BOWLERS = 1
VALID_CATEGORIES = ("BAT", "BOW", "AR", "WK")

CATEGORY_DISPLAY_NAMES = {
    "BAT": "Batsmen",
    "BOW": "Bowlers",
    "BWL": "Bowlers",
    "AR": "All-Rounders",
    "WK": "Wicketkeepers",
}

# UI category "BOW" maps to database category "BWL".
UI_TO_DB_CATEGORY = {
    "BAT": "BAT",
    "BOW": "BWL",
    "AR": "AR",
    "WK": "WK",
}
DB_TO_UI_CATEGORY = {db_ctg: ui_ctg for ui_ctg, db_ctg in UI_TO_DB_CATEGORY.items()}


def calculate_batting_points(scored: int, faced: int, fours: int, sixes: int) -> int:
    """Compute batting points for a player's innings."""
    points = scored // 2

    # Apply only the highest batting milestone bonus.
    if scored >= 100:
        points += 10
    elif scored >= 50:
        points += 5

    # Apply only the appropriate strike-rate bonus tier.
    if faced > 0:
        strike_rate = (scored / faced) * 100
        if 80 <= strike_rate <= 100:
            points += 2
        elif strike_rate > 100:
            points += 4

    points += fours * 1
    points += sixes * 2
    return points


def calculate_bowling_points(bowled: int, given: int, wkts: int) -> int:
    """Compute bowling points for a player's bowling spell."""
    points = wkts * 10

    # Apply only the highest bowling wicket-haul bonus.
    if wkts >= 5:
        points += 10
    elif wkts >= 3:
        points += 5

    if bowled > 0:
        overs = bowled / 6
        economy_rate = given / overs
        if economy_rate < 2:
            points += 10
        elif 2 <= economy_rate < 3.5:
            points += 7
        elif 3.5 <= economy_rate <= 4.5:
            points += 4

    return points


def calculate_fielding_points(catches: int, stumping: int, run_outs: int) -> int:
    """Compute fielding points for catches, stumpings, and run-outs."""
    return (catches + stumping + run_outs) * 10


def calculate_player_points_breakdown(match_row: Dict[str, int]) -> Dict[str, int]:
    """Compute batting, bowling, fielding, and total points for a single player."""
    batting = calculate_batting_points(
        scored=int(match_row.get("scored", 0)),
        faced=int(match_row.get("faced", 0)),
        fours=int(match_row.get("fours", 0)),
        sixes=int(match_row.get("sixes", 0)),
    )
    bowling = calculate_bowling_points(
        bowled=int(match_row.get("bowled", 0)),
        given=int(match_row.get("given", 0)),
        wkts=int(match_row.get("wkts", 0)),
    )
    fielding = calculate_fielding_points(
        catches=int(match_row.get("catches", 0)),
        stumping=int(match_row.get("stumping", 0)),
        run_outs=int(match_row.get("ro", 0)),
    )
    return {
        "batting": batting,
        "bowling": bowling,
        "fielding": fielding,
        "total": batting + bowling + fielding,
    }


def calculate_player_points(match_row: Dict[str, int]) -> int:
    """Compute total match points for a single player from match statistics."""
    return calculate_player_points_breakdown(match_row)["total"]


def calculate_team_points(match_rows: Iterable[Dict[str, int]]) -> Tuple[List[Tuple[str, int]], int]:
    """Compute individual player scores and total team score."""
    player_scores: List[Tuple[str, int]] = []
    total_score = 0
    for row in match_rows:
        points = calculate_player_points(row)
        player_scores.append((str(row["player"]), points))
        total_score += points
    return player_scores, total_score


def validate_player_addition(
    player_name: str,
    player_category: str,
    player_value: int,
    selected_players: List[str],
    category_counts: Dict[str, int],
    points_available: int,
) -> Optional[str]:
    """Return an error message if adding a player violates game rules, else None."""
    if player_name in selected_players:
        return f"{player_name} is already in your team."

    if len(selected_players) >= MAX_TEAM_SIZE:
        return f"You can't select more than {MAX_TEAM_SIZE} players."

    ui_category = DB_TO_UI_CATEGORY.get(player_category, player_category)
    if ui_category == "WK" and category_counts.get("WK", 0) >= MAX_WICKET_KEEPERS:
        return "You can't select more than one wicket-keeper."

    if player_value > points_available:
        return (
            f"Insufficient points available to select {player_name}. "
            f"Required: {player_value}, Available: {points_available}."
        )

    return None


def validate_team_for_save(
    team_name: str,
    selected_players: List[str],
    category_counts: Dict[str, int],
    total_points: int = 0,
) -> Optional[str]:
    """Return an error message if the team does not meet composition rules, else None."""
    if not team_name or not team_name.strip():
        return "Please create or open a team before saving."

    if len(set(selected_players)) != len(selected_players):
        return "A team cannot contain duplicate players."

    if len(selected_players) != MAX_TEAM_SIZE:
        return (
            f"A team must have exactly {MAX_TEAM_SIZE} players "
            f"(currently {len(selected_players)})."
        )

    wk_count = category_counts.get("WK", 0)
    if wk_count < MIN_WICKET_KEEPERS:
        return "A team must include at least one wicket-keeper (WK)."
    if wk_count > MAX_WICKET_KEEPERS:
        return "A team cannot have more than one wicket-keeper (WK)."

    if category_counts.get("BAT", 0) < MIN_BATSMEN:
        return "A team must include at least one batsman (BAT)."

    if category_counts.get("BOW", 0) < MIN_BOWLERS:
        return "A team must include at least one bowler (BOW)."

    if total_points > MAX_POINTS:
        return f"Team value ({total_points}) exceeds the {MAX_POINTS}-point budget."

    return None


def validate_team_for_evaluation(
    team_name: str,
    selected_players: List[str],
    category_counts: Dict[str, int],
    total_points: int = 0,
) -> Optional[str]:
    """Validate that a saved team satisfies all composition and budget rules before scoring."""
    return validate_team_for_save(
        team_name=team_name,
        selected_players=selected_players,
        category_counts=category_counts,
        total_points=total_points,
    )
