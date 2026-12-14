"""Automated tests for the Fantasy Cricket database, scoring, themes, and PyQt5 GUI."""

import os
import sqlite3
import sys
from unittest.mock import patch

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from PyQt5.QtWidgets import QApplication, QLineEdit  # noqa: E402

from db_manager import FantasyCricketDB  # noqa: E402
from main import (  # noqa: E402
    PAGE_BUILDER,
    PAGE_DASHBOARD,
    PAGE_LOGIN,
    EvaluateTeamDialog,
    FantasyCricketWindow,
)
from scoring import (  # noqa: E402
    calculate_batting_points,
    calculate_bowling_points,
    calculate_fielding_points,
    calculate_player_points,
    calculate_team_points,
    validate_player_addition,
    validate_team_for_evaluation,
    validate_team_for_save,
)
from setup_db import DEMO_MATCHES, initialize_database  # noqa: E402
from theme import DARK_PALETTE, LIGHT_PALETTE, build_stylesheet  # noqa: E402


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture
def temp_db(tmp_path):
    db_file = str(tmp_path / "test_fantasy.db")
    initialize_database(db_file, overwrite=True)
    return FantasyCricketDB(db_file)


def test_database_tables_and_indian_players_seed(temp_db):
    with sqlite3.connect(temp_db.db_path) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert tables == {"match", "stats", "teams"}

        match_cols = [row[1] for row in conn.execute("PRAGMA table_info(match)").fetchall()]
        assert match_cols == [
            "match_name", "player", "scored", "faced", "fours", "sixes",
            "bowled", "maiden", "given", "wkts", "catches", "stumping", "ro",
        ]

        stats_cols = [row[1] for row in conn.execute("PRAGMA table_info(stats)").fetchall()]
        assert stats_cols == ["player", "matches", "runs", "100s", "50s", "value", "ctg"]

        teams_cols = [row[1] for row in conn.execute("PRAGMA table_info(teams)").fetchall()]
        assert teams_cols == ["name", "players", "value"]

        assert conn.execute("SELECT COUNT(*) FROM stats").fetchone()[0] == 18
        assert conn.execute("SELECT COUNT(*) FROM match").fetchone()[0] == 18 * len(DEMO_MATCHES)

    assert set(temp_db.get_players_by_category("BAT")) == {
        "Virat Kohli", "Rohit Sharma", "Shubman Gill", "Suryakumar Yadav", "Yashasvi Jaiswal"
    }
    assert set(temp_db.get_players_by_category("BOW")) == {
        "Jasprit Bumrah", "Mohammed Shami", "Mohammed Siraj", "Kuldeep Yadav", "Arshdeep Singh"
    }
    assert set(temp_db.get_players_by_category("AR")) == {
        "Hardik Pandya", "Ravindra Jadeja", "Axar Patel", "Washington Sundar"
    }
    assert set(temp_db.get_players_by_category("WK")) == {
        "Rishabh Pant", "KL Rahul", "Sanju Samson", "Ishan Kishan"
    }


def test_startup_preserves_existing_user_teams(temp_db):
    players = [
        "Virat Kohli", "Rohit Sharma", "Shubman Gill", "Yashasvi Jaiswal",
        "Jasprit Bumrah", "Mohammed Siraj", "Kuldeep Yadav", "Arshdeep Singh",
        "Axar Patel", "Washington Sundar", "Ishan Kishan",
    ]
    temp_db.save_team("PreservedXI", players, 960)

    # Re-running initialize_database without overwrite must keep user teams intact
    initialize_database(temp_db.db_path, overwrite=False)
    assert "PreservedXI" in temp_db.get_team_names()
    loaded_players, loaded_value = temp_db.get_team("PreservedXI")
    assert loaded_players == players
    assert loaded_value == 960


def test_player_scoring_rules_and_boundaries(temp_db):
    rows = temp_db.get_match_stats_for_players(
        ["Virat Kohli", "Mohammed Shami", "Rishabh Pant", "Jasprit Bumrah"],
        match_name="Match 1 (Demo)",
    )
    scores, total = calculate_team_points(rows)
    score_map = dict(scores)

    # Virat Kohli: 104//2(52) + 100s(10) + SR>100(4) + 9*1 + 2*2 + (1+1)*10 = 99
    assert score_map["Virat Kohli"] == 99
    # Mohammed Shami: 2//2(1) + 5*10 + 5W(10) + econ 4.4(4) = 65
    assert score_map["Mohammed Shami"] == 65
    # Rishabh Pant: 62//2(31) + 50s(5) + SR>100(4) + 6*1 + 3*2 + (2+1)*10 = 82
    assert score_map["Rishabh Pant"] == 82
    # Jasprit Bumrah: 4//2(2) + SR=80.0(2) + 3*10 + 3W(5) + econ 3.2(7) = 46
    assert score_map["Jasprit Bumrah"] == 46
    assert total == 99 + 65 + 82 + 46


def test_scoring_milestone_exclusivity_and_zero_division_safety():
    # Century should award 10 (not 10 + 5)
    assert calculate_batting_points(scored=100, faced=100, fours=0, sixes=0) == 50 + 10 + 2
    # 5 wickets should award 10 (not 10 + 5)
    assert calculate_bowling_points(bowled=36, given=11, wkts=5) == 50 + 10 + 10
    # Economy 2.0 -> 7 pts
    assert calculate_bowling_points(bowled=36, given=12, wkts=0) == 7
    # Fielding
    assert calculate_fielding_points(2, 1, 1) == 40
    # Zero division safe
    assert calculate_player_points({"scored": 0, "faced": 0, "bowled": 0, "given": 0}) == 0


def test_validation_rules_duplicates_budget_and_categories():
    # Duplicate player prevention
    assert "already in your team" in validate_player_addition(
        "Virat Kohli", "BAT", 110, ["Virat Kohli"], {"BAT": 1, "BOW": 0, "AR": 0, "WK": 0}, 890
    )
    # Max 1 WK
    assert "more than one wicket-keeper" in validate_player_addition(
        "KL Rahul", "WK", 95, ["Rishabh Pant"], {"BAT": 0, "BOW": 0, "AR": 0, "WK": 1}, 905
    )
    # Max 11 players
    assert "more than 11 players" in validate_player_addition(
        "Virat Kohli", "BAT", 110, [f"P{i}" for i in range(11)], {"BAT": 4, "BOW": 4, "AR": 2, "WK": 1}, 200
    )
    # Budget exceeded
    assert "Insufficient points" in validate_player_addition(
        "Virat Kohli", "BAT", 110, ["Ishan Kishan"], {"BAT": 0, "BOW": 0, "AR": 0, "WK": 1}, 100
    )
    # Team save/eval validation
    assert validate_team_for_save("MyTeam", ["Virat Kohli"], {"BAT": 1, "BOW": 0, "AR": 0, "WK": 0}) is not None
    assert validate_team_for_save(
        "MyTeam", [f"P{i}" for i in range(11)], {"BAT": 5, "BOW": 4, "AR": 2, "WK": 0}, 900
    ) is not None
    assert validate_team_for_evaluation(
        "MyTeam", [f"P{i}" for i in range(11)], {"BAT": 5, "BOW": 4, "AR": 1, "WK": 1}, 1050
    ) is not None


def test_themes_have_no_gradients():
    for mode in ("light", "dark"):
        qss = build_stylesheet(mode)
        assert "gradient" not in qss.lower()
    assert LIGHT_PALETTE["window_bg"] != DARK_PALETTE["window_bg"]


def test_login_password_toggle_dashboard_and_theme_toggles(qapp, temp_db):
    window = FantasyCricketWindow(db=temp_db)
    assert window.ui.stackedPages.currentIndex() == PAGE_LOGIN

    # Password hidden by default, toggle shows and hides it
    assert window.ui.inputPassword.echoMode() == QLineEdit.Password
    window.ui.btnTogglePassword.setChecked(True)
    assert window.ui.inputPassword.echoMode() == QLineEdit.Normal
    assert window.ui.btnTogglePassword.text() == "Hide Password"
    window.ui.btnTogglePassword.setChecked(False)
    assert window.ui.inputPassword.echoMode() == QLineEdit.Password
    assert window.ui.btnTogglePassword.text() == "Show Password"

    # Invalid login blocked
    window.ui.inputUsername.setText("admin")
    window.ui.inputPassword.setText("wrongpass")
    window.handle_login()
    assert window.ui.stackedPages.currentIndex() == PAGE_LOGIN
    assert "Invalid password" in window.ui.labelLoginError.text()

    # Fill demo credentials & login -> Dashboard
    window.fill_demo_credentials()
    window.handle_login()
    assert window.ui.stackedPages.currentIndex() == PAGE_DASHBOARD
    assert window.ui.labelMetricPlayersValue.text() == "18"
    assert window.ui.labelMetricTeamsValue.text() == "0"

    # Dark Mode & Light Mode toggles
    window.ui.btnDarkMode.click()
    assert window.current_theme == "dark"
    assert window.ui.btnDarkMode.isChecked()
    window.ui.btnLightMode.click()
    assert window.current_theme == "light"
    assert window.ui.btnLightMode.isChecked()

    # Logout returns to Login
    window.handle_logout()
    assert window.ui.stackedPages.currentIndex() == PAGE_LOGIN


def test_gui_workflow_add_remove_save_open_evaluate(qapp, temp_db):
    window = FantasyCricketWindow(db=temp_db)

    # Initial state: category radios disabled and placeholders shown
    assert not window.ui.radioBat.isEnabled()
    assert window.ui.labelPointsAvailable.text() == "####"
    assert window.ui.labelTeamName.text() == "Displayed Here"

    # Create a new team
    with patch("main.QInputDialog.getText", return_value=("IndiaStars11", True)):
        window.new_team()

    assert window.ui.stackedPages.currentIndex() == PAGE_BUILDER
    assert window.team_name == "IndiaStars11"
    assert window.ui.radioBat.isEnabled()
    assert window.ui.radioBat.isChecked()
    assert window.ui.labelPointsAvailable.text() == "1000"
    assert window.ui.listAvailablePlayers.count() == 5

    # Panel view toggles (Available / Selected / Split)
    window.ui.btnViewAvailable.click()
    assert not window.ui.frameSelected.isHidden() or window.ui.frameAvailable.isVisibleTo(window)
    assert window.ui.btnViewAvailable.isChecked()
    window.ui.btnViewSelected.click()
    assert window.ui.btnViewSelected.isChecked()
    window.ui.btnViewBoth.click()
    assert window.ui.btnViewBoth.isChecked()

    # Add 4 BAT players
    for _ in range(4):
        window.add_player(window.ui.listAvailablePlayers.item(0))
    assert window.category_counts["BAT"] == 4
    assert window.ui.listAvailablePlayers.count() == 1

    # Remove 1 BAT player and verify refund & reappearance
    points_before_remove = window.points_available
    window.remove_player(window.ui.listSelectedPlayers.item(0))
    assert window.category_counts["BAT"] == 3
    assert window.points_available > points_before_remove
    assert window.ui.listAvailablePlayers.count() == 2

    # Add Yashasvi Jaiswal (85) -> 4 BAT: Rohit(105) + Gill(95) + SKY(95) + Jaiswal(85) = 380
    window.add_player(window.ui.listAvailablePlayers.item(1))
    assert window.category_counts["BAT"] == 4

    # Switch to BOW and add 4 bowlers: Shami(95), Siraj(85), Kuldeep(90), Arshdeep(80) -> 350, total = 730
    window.ui.radioBow.setChecked(True)
    assert window.ui.listAvailablePlayers.count() == 5
    window.add_player(window.ui.listAvailablePlayers.item(1))  # Mohammed Shami (95)
    window.add_player(window.ui.listAvailablePlayers.item(1))  # Mohammed Siraj (85)
    window.add_player(window.ui.listAvailablePlayers.item(1))  # Kuldeep Yadav (90)
    window.add_player(window.ui.listAvailablePlayers.item(1))  # Arshdeep Singh (80)

    # Switch to AR and add Axar Patel (85) + Washington Sundar (75) -> 160, total = 890
    window.ui.radioAr.setChecked(True)
    assert window.ui.listAvailablePlayers.count() == 4
    window.add_player(window.ui.listAvailablePlayers.item(2))  # Axar Patel (85)
    window.add_player(window.ui.listAvailablePlayers.item(2))  # Washington Sundar (75)

    # Switch to WK and add Sanju Samson (85) -> total = 975, 11 players!
    window.ui.radioWk.setChecked(True)
    assert window.ui.listAvailablePlayers.count() == 4
    window.add_player(window.ui.listAvailablePlayers.item(2))  # Sanju Samson (85)

    # Try adding 12th player -> blocked
    with patch("main.QMessageBox.critical") as mock_crit:
        window.add_player(window.ui.listAvailablePlayers.item(0))
        mock_crit.assert_called_once()

    assert len(window.selected_players) == 11
    assert window.points_used == 975
    assert window.points_available == 25

    # Save team
    with patch("main.QMessageBox.information") as mock_info:
        window.save_team()
        mock_info.assert_called_once()

    assert "IndiaStars11" in temp_db.get_team_names()

    # Open team in a fresh window
    window2 = FantasyCricketWindow(db=temp_db)
    assert window2.load_team_by_name("IndiaStars11")
    assert len(window2.selected_players) == 11
    assert window2.points_used == 975
    assert window2.ui.labelWkCount.text() == "1"
    assert window2.ui.labelSelectedTotalCount.text() == "11 / 11"

    # Evaluate team across different matches
    dialog = EvaluateTeamDialog(temp_db)
    assert dialog.ui.comboSelectMatch.count() == 3
    dialog.ui.comboSelectTeam.setCurrentText("IndiaStars11")
    dialog.ui.comboSelectMatch.setCurrentText("Match 1 (Demo)")
    dialog.calculate_score()
    assert dialog.ui.listEvalPlayers.count() == 11
    assert dialog.ui.listEvalPoints.count() == 11
    score_m1 = int(dialog.ui.labelTotalPoints.text())
    assert score_m1 > 0

    dialog.ui.comboSelectMatch.setCurrentText("Match 2 (Demo)")
    dialog.calculate_score()
    score_m2 = int(dialog.ui.labelTotalPoints.text())
    assert score_m2 > 0
    assert score_m2 != score_m1


def test_invalid_team_cannot_be_evaluated(qapp, temp_db):
    # Insert an invalid team directly in DB (only 2 players)
    temp_db.save_team("BrokenTeam", ["Virat Kohli", "Jasprit Bumrah"], 220)
    dialog = EvaluateTeamDialog(temp_db)
    dialog.ui.comboSelectTeam.setCurrentText("BrokenTeam")
    with patch("main.QMessageBox.warning") as mock_warn:
        dialog.calculate_score()
        mock_warn.assert_called_once()
    assert dialog.ui.listEvalPlayers.count() == 0
    assert dialog.ui.labelTotalPoints.text() == "0"
