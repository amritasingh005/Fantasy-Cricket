"""Main entry point and GUI controllers for the Fantasy Cricket application."""

import sys
from typing import Any, Dict, List, Optional

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QButtonGroup,
    QDialog,
    QInputDialog,
    QLineEdit,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
)

from db_manager import DatabaseError, FantasyCricketDB
from player_manager import PlayerManager
from scoring import (
    MAX_POINTS,
    MAX_TEAM_SIZE,
    calculate_player_points_breakdown,
    calculate_team_points,
)
from team_manager import TeamManager
from theme import build_stylesheet
from ui_evaluate_team import Ui_EvaluateDialog
from ui_fantasy_cricket import Ui_MainWindow

DEMO_ACCOUNTS: Dict[str, str] = {
    "admin": "cricket123",
    "coach": "fantasy2026",
}

PAGE_LOGIN = 0
PAGE_DASHBOARD = 1
PAGE_BUILDER = 2


class EvaluateTeamDialog(QDialog):
    """Dialog for evaluating a saved fantasy team's match performance."""

    def __init__(
        self,
        db: FantasyCricketDB,
        parent: Optional[QMainWindow] = None,
        theme_mode: str = "light",
    ) -> None:
        super().__init__(parent)
        self.db = db
        self.team_manager = TeamManager(db)
        self.ui = Ui_EvaluateDialog()
        self.ui.setupUi(self)
        self._current_match_rows: Dict[str, Dict[str, Any]] = {}

        if QApplication.instance() is None or parent is None:
            self.setStyleSheet(build_stylesheet(theme_mode))

        self._populate_selectors()
        self.ui.btnCalculateScore.clicked.connect(self.calculate_score)
        self.ui.btnCloseEval.clicked.connect(self.accept)
        self.ui.comboSelectTeam.currentTextChanged.connect(self._clear_results)
        self.ui.comboSelectMatch.currentTextChanged.connect(self._clear_results)
        self.ui.listEvalPlayers.currentRowChanged.connect(self._on_eval_player_selected)
        self.ui.listEvalPoints.currentRowChanged.connect(self._on_eval_points_selected)

    def _populate_selectors(self) -> None:
        """Populate team and match dropdown menus."""
        self.ui.comboSelectTeam.clear()
        self.ui.comboSelectMatch.clear()

        try:
            teams = self.db.get_team_names()
            matches = self.db.get_available_matches()
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            teams = []
            matches = []

        if teams:
            self.ui.comboSelectTeam.addItems(teams)
            self.ui.btnCalculateScore.setEnabled(True)
        else:
            self.ui.comboSelectTeam.addItem("No Saved Teams")
            self.ui.btnCalculateScore.setEnabled(False)

        if matches:
            self.ui.comboSelectMatch.addItems(matches)
        else:
            self.ui.comboSelectMatch.addItem("No Matches Available")
            self.ui.btnCalculateScore.setEnabled(False)

    def _clear_results(self) -> None:
        """Reset displayed player scores when team or match changes."""
        self._current_match_rows = {}
        self.ui.listEvalPlayers.clear()
        self.ui.listEvalPoints.clear()
        self.ui.labelTotalPoints.setText("0")
        self.ui.labelEvalBreakdown.setText(
            'Select a team and match, then click "Calculate Score". '
            "Click any player above to view their batting, bowling, and fielding breakdown."
        )

    def _on_eval_player_selected(self, row: int) -> None:
        """Synchronize points selection and show breakdown for the chosen player."""
        if row < 0:
            return
        if self.ui.listEvalPoints.currentRow() != row:
            self.ui.listEvalPoints.setCurrentRow(row)
        item = self.ui.listEvalPlayers.item(row)
        if item is None:
            return
        player_name = item.text()
        match_row = self._current_match_rows.get(player_name)
        if match_row is None:
            return
        breakdown = calculate_player_points_breakdown(match_row)
        overs = int(match_row.get("bowled", 0)) / 6
        self.ui.labelEvalBreakdown.setText(
            f"{player_name} ({self.ui.comboSelectMatch.currentText()}): "
            f"Batting {breakdown['batting']} pts "
            f"({match_row.get('scored', 0)} runs, {match_row.get('faced', 0)} balls, "
            f"{match_row.get('fours', 0)}x4, {match_row.get('sixes', 0)}x6) | "
            f"Bowling {breakdown['bowling']} pts "
            f"({overs:.1f} ov, {match_row.get('given', 0)} runs, {match_row.get('wkts', 0)} wkts) | "
            f"Fielding {breakdown['fielding']} pts "
            f"({match_row.get('catches', 0)} catches, {match_row.get('stumping', 0)} st, "
            f"{match_row.get('ro', 0)} ro)  =>  Total: {breakdown['total']} pts"
        )

    def _on_eval_points_selected(self, row: int) -> None:
        """Keep the players list row synchronized when clicking the points list."""
        if row >= 0 and self.ui.listEvalPlayers.currentRow() != row:
            self.ui.listEvalPlayers.setCurrentRow(row)

    def calculate_score(self) -> None:
        """Validate the selected team and calculate player-wise and total match points."""
        team_name = self.ui.comboSelectTeam.currentText()
        match_name = self.ui.comboSelectMatch.currentText()

        if not team_name or team_name == "No Saved Teams":
            QMessageBox.warning(self, "Evaluate Team", "Please save a valid team first.")
            return

        if not match_name or match_name == "No Matches Available":
            QMessageBox.warning(self, "Evaluate Team", "No match scorecard data available.")
            return

        try:
            validation_error = self.team_manager.validate_saved_team_for_evaluation(team_name)
            if validation_error:
                QMessageBox.warning(self, "Invalid Team", validation_error)
                return

            team_data = self.db.get_team(team_name)
            if team_data is None:
                QMessageBox.warning(self, "Evaluate Team", f"Team '{team_name}' was not found.")
                return

            players, _ = team_data
            match_rows = self.db.get_match_stats_for_players(players, match_name=match_name)
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        if not match_rows:
            QMessageBox.warning(
                self,
                "Evaluate Team",
                f"No match data found for '{match_name}'.",
            )
            return

        self._current_match_rows = {str(row["player"]): row for row in match_rows}
        player_scores, total_score = calculate_team_points(match_rows)
        self.ui.listEvalPlayers.clear()
        self.ui.listEvalPoints.clear()

        for player_name, points in player_scores:
            self.ui.listEvalPlayers.addItem(player_name)
            self.ui.listEvalPoints.addItem(str(points))

        self.ui.labelTotalPoints.setText(str(total_score))
        if self.ui.listEvalPlayers.count() > 0:
            self.ui.listEvalPlayers.setCurrentRow(0)


class FantasyCricketWindow(QMainWindow):
    """Main window for login, dashboard, team building, and evaluation."""

    def __init__(self, db: Optional[FantasyCricketDB] = None) -> None:
        super().__init__()
        self.db = db if db is not None else FantasyCricketDB()
        self.player_manager = PlayerManager(self.db)
        self.team_manager = TeamManager(self.db)

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.current_user: str = ""
        self.current_theme: str = "light"

        self._category_radios = {
            "BAT": self.ui.radioBat,
            "BOW": self.ui.radioBow,
            "AR": self.ui.radioAr,
            "WK": self.ui.radioWk,
        }

        self._setup_button_groups()
        self._connect_signals()
        self.apply_theme("light")
        self._update_navigation_chrome()
        self.refresh_dashboard()
        self.ui.stackedPages.setCurrentIndex(PAGE_LOGIN)

    # Compatibility properties exposing active team state cleanly
    @property
    def team_name(self) -> str:
        return self.team_manager.team_name

    @property
    def selected_players(self) -> List[str]:
        return self.team_manager.selected_players

    @property
    def category_counts(self) -> Dict[str, int]:
        return self.team_manager.category_counts

    @property
    def points_available(self) -> int:
        return self.team_manager.points_available

    @property
    def points_used(self) -> int:
        return self.team_manager.points_used

    def _setup_button_groups(self) -> None:
        """Group exclusive toggle buttons for theme and player panel views."""
        self._theme_group = QButtonGroup(self)
        self._theme_group.setExclusive(True)
        self._theme_group.addButton(self.ui.btnLightMode)
        self._theme_group.addButton(self.ui.btnDarkMode)

        self._view_group = QButtonGroup(self)
        self._view_group.setExclusive(True)
        self._view_group.addButton(self.ui.btnViewBoth)
        self._view_group.addButton(self.ui.btnViewAvailable)
        self._view_group.addButton(self.ui.btnViewSelected)

    def _connect_signals(self) -> None:
        """Wire menu actions, login/dashboard navigation, toggles, and player lists."""
        # Theme toggles
        self.ui.btnLightMode.clicked.connect(lambda: self.apply_theme("light"))
        self.ui.btnDarkMode.clicked.connect(lambda: self.apply_theme("dark"))

        # Login screen
        self.ui.btnTogglePassword.toggled.connect(self.toggle_password_visibility)
        self.ui.btnFillDemo.clicked.connect(self.fill_demo_credentials)
        self.ui.btnLogin.clicked.connect(self.handle_login)
        self.ui.inputUsername.returnPressed.connect(self.handle_login)
        self.ui.inputPassword.returnPressed.connect(self.handle_login)

        # Dashboard screen
        self.ui.btnNavDashboard.clicked.connect(self.go_to_dashboard)
        self.ui.btnDashNewTeam.clicked.connect(self.new_team)
        self.ui.btnDashOpenTeam.clicked.connect(self.open_team)
        self.ui.btnDashEvaluate.clicked.connect(self.evaluate_team)
        self.ui.btnDashLogout.clicked.connect(self.handle_logout)
        self.ui.btnDashOpenSelected.clicked.connect(self.open_selected_dashboard_team)
        self.ui.listDashSavedTeams.itemDoubleClicked.connect(
            lambda _item: self.open_selected_dashboard_team()
        )

        # Builder menu & toolbar buttons
        self.ui.actionNewTeam.triggered.connect(self.new_team)
        self.ui.actionOpenTeam.triggered.connect(self.open_team)
        self.ui.actionSaveTeam.triggered.connect(self.save_team)
        self.ui.actionEvaluateTeam.triggered.connect(self.evaluate_team)

        self.ui.btnNewTeam.clicked.connect(self.new_team)
        self.ui.btnOpenTeam.clicked.connect(self.open_team)
        self.ui.btnSaveTeam.clicked.connect(self.save_team)
        self.ui.btnEvaluateScore.clicked.connect(self.evaluate_team)

        # Panel view toggles (Split / Available / Selected)
        self.ui.btnViewBoth.clicked.connect(lambda: self.set_panel_view("both"))
        self.ui.btnViewAvailable.clicked.connect(lambda: self.set_panel_view("available"))
        self.ui.btnViewSelected.clicked.connect(lambda: self.set_panel_view("selected"))

        # Category toggles
        for category, radio in self._category_radios.items():
            radio.toggled.connect(
                lambda checked, ctg=category: self._on_category_toggled(checked, ctg)
            )

        # Player list selection, statistics preview, add & remove
        self.ui.listAvailablePlayers.itemDoubleClicked.connect(self.add_player)
        self.ui.listSelectedPlayers.itemDoubleClicked.connect(self.remove_player)
        self.ui.listAvailablePlayers.currentItemChanged.connect(
            lambda cur, _prev: self._show_player_stats_for_item(cur)
        )
        self.ui.listSelectedPlayers.currentItemChanged.connect(
            lambda cur, _prev: self._show_player_stats_for_item(cur)
        )
        self.ui.btnAddPlayer.clicked.connect(self._add_currently_selected_player)
        self.ui.btnRemovePlayer.clicked.connect(self._remove_currently_selected_player)

    def apply_theme(self, mode: str) -> None:
        """Apply solid-colour Light Mode or Dark Mode stylesheet across the app."""
        normalized = "dark" if mode == "dark" else "light"
        self.current_theme = normalized
        stylesheet = build_stylesheet(normalized)

        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(stylesheet)
        else:
            self.setStyleSheet(stylesheet)

        self.ui.btnLightMode.setChecked(normalized == "light")
        self.ui.btnDarkMode.setChecked(normalized == "dark")
        self.ui.statusbar.showMessage(
            f"{'Dark' if normalized == 'dark' else 'Light'} Mode enabled.", 3000
        )

    def toggle_password_visibility(self, show: bool) -> None:
        """Toggle password field visibility between masked and plain text."""
        if show:
            self.ui.inputPassword.setEchoMode(QLineEdit.Normal)
            self.ui.btnTogglePassword.setText("Hide Password")
        else:
            self.ui.inputPassword.setEchoMode(QLineEdit.Password)
            self.ui.btnTogglePassword.setText("Show Password")

    def fill_demo_credentials(self) -> None:
        """Populate the login form with demo credentials for quick access."""
        self.ui.inputUsername.setText("admin")
        self.ui.inputPassword.setText("cricket123")
        self.ui.labelLoginError.setText("")

    def handle_login(self) -> None:
        """Validate username and password and navigate to the Home Dashboard."""
        username = self.ui.inputUsername.text().strip()
        password = self.ui.inputPassword.text()

        if not username:
            self.ui.labelLoginError.setText("Please enter a username.")
            return
        if not password:
            self.ui.labelLoginError.setText("Please enter a password.")
            return
        if len(password) < 4:
            self.ui.labelLoginError.setText("Password must be at least 4 characters.")
            return

        expected_demo_pw = DEMO_ACCOUNTS.get(username.lower())
        if expected_demo_pw is not None and password != expected_demo_pw:
            self.ui.labelLoginError.setText(
                f"Invalid password for '{username}'. Demo password is '{expected_demo_pw}'."
            )
            return

        self.ui.labelLoginError.setText("")
        self.current_user = username
        self.ui.labelDashGreeting.setText(f"Welcome, {username}!")
        self._update_navigation_chrome()
        self.refresh_dashboard()
        self.ui.stackedPages.setCurrentIndex(PAGE_DASHBOARD)
        self.ui.statusbar.showMessage(f"Signed in as {username}.", 3000)

    def handle_logout(self) -> None:
        """Log out the current user and return to the Login screen."""
        self.current_user = ""
        self.ui.inputPassword.clear()
        self.ui.btnTogglePassword.setChecked(False)
        self.ui.labelLoginError.setText("")
        self._update_navigation_chrome()
        self.ui.stackedPages.setCurrentIndex(PAGE_LOGIN)
        self.ui.statusbar.showMessage("Logged out.", 3000)

    def go_to_dashboard(self) -> None:
        """Navigate back to the Home Dashboard and refresh saved team metrics."""
        self.refresh_dashboard()
        self.ui.stackedPages.setCurrentIndex(PAGE_DASHBOARD)
        self._update_navigation_chrome()

    def _update_navigation_chrome(self) -> None:
        """Show user badge and dashboard button cleanly based on login state."""
        logged_in = bool(self.current_user)
        self.ui.labelActiveUser.setVisible(logged_in)
        self.ui.labelActiveUser.setText(f"User: {self.current_user}" if logged_in else "")
        self.ui.btnNavDashboard.setVisible(logged_in)

    def refresh_dashboard(self) -> None:
        """Update dashboard player counts, saved teams count, and team list."""
        try:
            players_count = len(self.player_manager.get_all_profiles())
            summaries = self.db.get_saved_teams_summary()
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        self.ui.labelMetricPlayersValue.setText(str(players_count))
        self.ui.labelMetricTeamsValue.setText(str(len(summaries)))

        self.ui.listDashSavedTeams.clear()
        has_teams = len(summaries) > 0
        self.ui.labelDashTeamsEmpty.setVisible(not has_teams)
        self.ui.btnDashOpenSelected.setEnabled(has_teams)

        for name, count, value in summaries:
            item = QListWidgetItem(f"{name}  —  {count}/{MAX_TEAM_SIZE} players  |  {value} pts")
            item.setData(Qt.UserRole, name)
            self.ui.listDashSavedTeams.addItem(item)

        if has_teams:
            self.ui.listDashSavedTeams.setCurrentRow(0)

    def open_selected_dashboard_team(self) -> None:
        """Load the team currently highlighted on the dashboard into the Team Builder."""
        item = self.ui.listDashSavedTeams.currentItem()
        if item is None:
            QMessageBox.information(self, "Open Team", "Select a saved team from the list first.")
            return
        team_name = item.data(Qt.UserRole) or item.text()
        self.load_team_by_name(str(team_name))

    def set_panel_view(self, mode: str) -> None:
        """Switch between split view, Available Players only, or Selected Players only."""
        show_avail = mode in ("both", "available")
        show_selected = mode in ("both", "selected")
        self.ui.frameAvailable.setVisible(show_avail)
        self.ui.frameSelected.setVisible(show_selected)
        self.ui.labelArrow.setVisible(mode == "both")

        self.ui.btnViewBoth.setChecked(mode == "both")
        self.ui.btnViewAvailable.setChecked(mode == "available")
        self.ui.btnViewSelected.setChecked(mode == "selected")

    def _set_category_radios_enabled(self, enabled: bool) -> None:
        """Enable or disable all category selection toggle buttons."""
        for radio in self._category_radios.values():
            radio.setEnabled(enabled)
        self.ui.btnAddPlayer.setEnabled(enabled)
        self.ui.btnRemovePlayer.setEnabled(enabled)

    def _active_category(self) -> Optional[str]:
        """Return the currently selected UI category code, if any."""
        for category, radio in self._category_radios.items():
            if radio.isChecked():
                return category
        return None

    def _reset_team_state(self, team_name: str) -> None:
        """Initialize state for a newly created or newly loaded team."""
        self.team_manager.reset(team_name)
        self.ui.listSelectedPlayers.clear()
        self.ui.labelTeamName.setText(team_name)
        self._set_category_radios_enabled(True)
        self.update_summary_labels()
        self._update_empty_states()
        self.ui.stackedPages.setCurrentIndex(PAGE_BUILDER)

    def update_summary_labels(self) -> None:
        """Refresh category counts, total selected count, and points labels."""
        self.ui.labelBatCount.setText(str(self.category_counts["BAT"]))
        self.ui.labelBowCount.setText(str(self.category_counts["BOW"]))
        self.ui.labelArCount.setText(str(self.category_counts["AR"]))
        self.ui.labelWkCount.setText(str(self.category_counts["WK"]))
        self.ui.labelSelectedTotalCount.setText(
            f"{len(self.selected_players)} / {MAX_TEAM_SIZE}"
        )
        self.ui.labelPointsAvailable.setText(str(self.points_available))
        self.ui.labelPointsUsed.setText(str(self.points_used))

    def _update_empty_states(self) -> None:
        """Show helpful empty-state messages when Available or Selected lists have no items."""
        avail_empty = self.ui.listAvailablePlayers.count() == 0
        if avail_empty:
            if not self.team_name:
                self.ui.labelAvailableEmpty.setText(
                    "Create a new team or open a saved team to browse players by category."
                )
            else:
                self.ui.labelAvailableEmpty.setText(
                    "All players in this category have been selected."
                )
        self.ui.labelAvailableEmpty.setVisible(avail_empty)

        sel_empty = self.ui.listSelectedPlayers.count() == 0
        self.ui.labelSelectedEmpty.setVisible(sel_empty)

    def _show_player_stats_for_item(self, item: Optional[QListWidgetItem]) -> None:
        """Update the Player Statistics Card for the currently focused player."""
        if item is None:
            return
        player_name = str(item.data(Qt.UserRole) or item.text())
        try:
            profile = self.player_manager.get_profile(player_name)
        except DatabaseError:
            return
        if profile is None:
            return
        self.ui.labelStatsTitle.setText(f"{profile.name} — Sample Demo Statistics")
        self.ui.labelStatsDetail.setText(profile.format_demo_summary())

    def _on_category_toggled(self, checked: bool, ui_category: str) -> None:
        """Load available players when a category toggle button is checked."""
        if checked:
            self.load_available_players(ui_category)

    def load_available_players(self, ui_category: str) -> None:
        """Populate the left list widget with unselected players of the given category."""
        try:
            profiles = self.player_manager.get_available_players(
                ui_category, self.selected_players
            )
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        self.ui.listAvailablePlayers.clear()
        for profile in profiles:
            item = QListWidgetItem(profile.name)
            item.setData(Qt.UserRole, profile.name)
            item.setToolTip(profile.format_demo_summary())
            self.ui.listAvailablePlayers.addItem(item)

        self._update_empty_states()
        if self.ui.listAvailablePlayers.count() > 0:
            self.ui.listAvailablePlayers.setCurrentRow(0)

    def new_team(self) -> None:
        """Prompt for a new team name and reset the workspace for selection."""
        name, accepted = QInputDialog.getText(self, "New Team", "Enter name of team:")
        if not accepted:
            return

        cleaned_name = name.strip()
        if not cleaned_name:
            QMessageBox.warning(self, "Invalid Name", "Team name cannot be empty.")
            return

        self._reset_team_state(cleaned_name)
        if self.ui.radioBat.isChecked():
            self.load_available_players("BAT")
        else:
            self.ui.radioBat.setChecked(True)
        self.ui.statusbar.showMessage(f"Building new team '{cleaned_name}'.", 3000)

    def open_team(self) -> None:
        """Let the user choose a saved team from the database and load it."""
        try:
            team_names = self.db.get_team_names()
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        if not team_names:
            QMessageBox.information(self, "Open Team", "No saved teams found in the database.")
            return

        chosen_team, accepted = QInputDialog.getItem(
            self, "Open Team", "Choose a team:", team_names, 0, False
        )
        if not accepted or not chosen_team:
            return

        self.load_team_by_name(chosen_team)

    def load_team_by_name(self, team_name: str) -> bool:
        """Load the named team into the Team Builder. Returns True on success."""
        try:
            loaded = self.team_manager.load_team(team_name)
            stats_map = self.db.get_all_player_stats_map()
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return False

        if not loaded:
            QMessageBox.warning(self, "Open Team", f"Team '{team_name}' was not found.")
            return False

        self.ui.listSelectedPlayers.clear()
        self.ui.labelTeamName.setText(self.team_name)
        self._set_category_radios_enabled(True)
        self.ui.stackedPages.setCurrentIndex(PAGE_BUILDER)

        for player in self.selected_players:
            item = QListWidgetItem(player)
            item.setData(Qt.UserRole, player)
            if player in stats_map:
                value, db_ctg = stats_map[player]
                item.setToolTip(f"Category: {db_ctg} | Value: {value} pts (Demo)")
            self.ui.listSelectedPlayers.addItem(item)

        self.update_summary_labels()
        self._update_empty_states()

        active_ctg = self._active_category()
        if active_ctg:
            self.load_available_players(active_ctg)
        else:
            self.ui.radioBat.setChecked(True)

        self.ui.statusbar.showMessage(f"Opened team '{team_name}'.", 3000)
        return True

    def _add_currently_selected_player(self) -> None:
        """Add the currently highlighted player in Available Players."""
        item = self.ui.listAvailablePlayers.currentItem()
        if item is None:
            QMessageBox.information(
                self, "Add Player", "Please select a player from Available Players first."
            )
            return
        self.add_player(item)

    def _remove_currently_selected_player(self) -> None:
        """Remove the currently highlighted player in Selected Players."""
        item = self.ui.listSelectedPlayers.currentItem()
        if item is None:
            QMessageBox.information(
                self, "Remove Player", "Please select a player from Selected Players first."
            )
            return
        self.remove_player(item)

    def add_player(self, item: QListWidgetItem) -> None:
        """Move a player from available list to selected list if valid."""
        player_name = str(item.data(Qt.UserRole) or item.text())
        try:
            success, result = self.team_manager.add_player(player_name)
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        if not success:
            QMessageBox.critical(self, "Selection Error", result)
            return

        row = self.ui.listAvailablePlayers.row(item)
        self.ui.listAvailablePlayers.takeItem(row)

        selected_item = QListWidgetItem(player_name)
        selected_item.setData(Qt.UserRole, player_name)
        self.ui.listSelectedPlayers.addItem(selected_item)

        self.update_summary_labels()
        self._update_empty_states()
        self._show_player_stats_for_item(selected_item)

    def remove_player(self, item: QListWidgetItem) -> None:
        """Remove a player from the selected list and refund points."""
        player_name = str(item.data(Qt.UserRole) or item.text())
        try:
            removed, ui_category = self.team_manager.remove_player(player_name)
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        if not removed:
            return

        row = self.ui.listSelectedPlayers.row(item)
        self.ui.listSelectedPlayers.takeItem(row)
        self.update_summary_labels()

        if ui_category is not None and self._active_category() == ui_category:
            self.load_available_players(ui_category)
        else:
            self._update_empty_states()

    def save_team(self) -> None:
        """Validate the current team and persist it to the database."""
        try:
            error_msg = self.team_manager.save_active_team()
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return

        if error_msg:
            QMessageBox.warning(self, "Save Team", error_msg)
            return

        self.refresh_dashboard()
        QMessageBox.information(
            self, "Save Team", f"Team '{self.team_name}' saved successfully!"
        )
        self.ui.statusbar.showMessage(f"Team '{self.team_name}' saved.", 3000)

    def evaluate_team(self) -> None:
        """Open the Evaluate Score modal dialog."""
        dialog = EvaluateTeamDialog(self.db, parent=self, theme_mode=self.current_theme)
        dialog.exec_()


def main() -> int:
    """Launch the Fantasy Cricket desktop application."""
    app = QApplication(sys.argv)
    window = FantasyCricketWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
