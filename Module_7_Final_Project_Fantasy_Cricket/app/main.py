import sys
import sqlite3

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QMessageBox,
    QInputDialog,
)
from PyQt5 import uic


DATABASE = "database/fantasy.db"
UI_FILE = "app/dream.ui"

MAX_POINTS = 1000
REQUIRED_TEAM_SIZE = 11

CATEGORY_LIMITS = {
    "BAT": 5,
    "BWL": 5,
    "AR": 3,
    "WK": 1,
}


class FantasyCricketApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.window = uic.loadUi(UI_FILE)

        self.selected_players = {}
        self.points_used = 0
        self.team_name = ""
        self.team_active = False

        self.create_manage_teams_menu()

        self.load_categories()
        self.update_points_display()
        self.set_selection_enabled(False)

        self.window.categoryComboBox.currentTextChanged.connect(
            self.load_players_by_category
        )

        self.window.addPlayerButton.clicked.connect(
            self.add_player
        )

        self.window.removePlayerButton.clicked.connect(
            self.remove_player
        )

    def get_connection(self):
        return sqlite3.connect(DATABASE)

    def create_manage_teams_menu(self):
        menu_bar = self.window.menuBar()

        self.manage_teams_menu = menu_bar.addMenu("Manage Teams")

        self.new_team_action = self.manage_teams_menu.addAction(
            "New Team"
        )

        self.save_team_action = self.manage_teams_menu.addAction(
            "Save Team"
        )
    
        self.open_team_action = self.manage_teams_menu.addAction(
            "Open Team"
        )

        self.evaluate_score_action = self.manage_teams_menu.addAction(
            "Evaluate Score"
        )

        self.new_team_action.triggered.connect(
            self.create_new_team
        )

        self.save_team_action.triggered.connect(
            self.save_team
        )

        self.open_team_action.triggered.connect(
            self.open_team
        )

        self.evaluate_score_action.triggered.connect(
            self.evaluate_score
        )

    def set_selection_enabled(self, enabled):
        self.window.categoryComboBox.setEnabled(enabled)
        self.window.availablePlayersList.setEnabled(enabled)
        self.window.selectedPlayersList.setEnabled(enabled)
        self.window.addPlayerButton.setEnabled(enabled)
        self.window.removePlayerButton.setEnabled(enabled)

    def update_points_display(self):
        self.window.pointsAvailableLabel.setText(
            str(MAX_POINTS - self.points_used)
        )

        self.window.pointsUsedLabel.setText(
            str(self.points_used)
        )

    def load_categories(self):
        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT DISTINCT ctg FROM stats ORDER BY ctg"
        )

        categories = cursor.fetchall()
        connection.close()

        self.window.categoryComboBox.clear()

        for (category,) in categories:
            self.window.categoryComboBox.addItem(category)

        if categories:
            self.load_players_by_category(categories[0][0])

    def load_players_by_category(self, category):
        if not self.team_active:
            self.window.availablePlayersList.clear()
            return

        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT player, value
            FROM stats
            WHERE ctg = ?
            ORDER BY player
            """,
            (category,)
        )

        players = cursor.fetchall()
        connection.close()

        self.window.availablePlayersList.clear()

        for player, value in players:
            if player in self.selected_players:
                continue

            self.window.availablePlayersList.addItem(
                f"{player} - {value} points"
            )

            item = self.window.availablePlayersList.item(
                self.window.availablePlayersList.count() - 1
            )

            item.setData(Qt.UserRole, player)
            item.setData(Qt.UserRole + 1, value)
            item.setData(Qt.UserRole + 2, category)

    def get_category_count(self, category):
        return sum(
            1
            for player in self.selected_players
            if self.selected_players[player]["category"] == category
        )

    def create_new_team(self):
        team_name, ok = QInputDialog.getText(
            self.window,
            "New Team",
            "Enter team name:"
        )

        if not ok:
            return

        team_name = team_name.strip()

        if not team_name:
            QMessageBox.warning(
                self.window,
                "Invalid Team Name",
                "Team name cannot be empty."
            )
            return

        self.team_name = team_name
        self.team_active = True

        self.selected_players.clear()
        self.points_used = 0

        self.window.selectedPlayersList.clear()

        self.update_points_display()
        self.set_selection_enabled(True)

        self.load_players_by_category(
            self.window.categoryComboBox.currentText()
        )

    def add_player(self):
        if not self.team_active:
            return

        item = self.window.availablePlayersList.currentItem()

        if item is None:
            return

        player = item.data(Qt.UserRole)
        value = item.data(Qt.UserRole + 1)
        category = item.data(Qt.UserRole + 2)

        if player in self.selected_players:
            return

        current_count = self.get_category_count(category)
        category_limit = CATEGORY_LIMITS.get(category)

        if category_limit is not None and current_count >= category_limit:
            QMessageBox.warning(
                self.window,
                "Selection Error",
                f"You can't select more than {category_limit} "
                f"players from {category} category."
            )
            return

        if self.points_used + value > MAX_POINTS:
            QMessageBox.warning(
                self.window,
                "Selection Error",
                "You have exhausted your points."
            )
            return

        self.selected_players[player] = {
            "value": value,
            "category": category,
        }

        self.points_used += value

        self.window.selectedPlayersList.addItem(
            f"{player} - {value} points"
        )

        selected_item = self.window.selectedPlayersList.item(
            self.window.selectedPlayersList.count() - 1
        )

        selected_item.setData(Qt.UserRole, player)
        selected_item.setData(Qt.UserRole + 1, value)
        selected_item.setData(Qt.UserRole + 2, category)

        self.update_points_display()

        self.load_players_by_category(
            self.window.categoryComboBox.currentText()
        )

    def remove_player(self):
        if not self.team_active:
            return

        item = self.window.selectedPlayersList.currentItem()

        if item is None:
            return

        player = item.data(Qt.UserRole)

        if player not in self.selected_players:
            return

        value = self.selected_players[player]["value"]

        self.selected_players.pop(player)
        self.points_used -= value

        row = self.window.selectedPlayersList.row(item)
        self.window.selectedPlayersList.takeItem(row)

        self.update_points_display()

        self.load_players_by_category(
            self.window.categoryComboBox.currentText()
        )

    def open_team(self):
        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM teams ORDER BY name"
        )

        teams = cursor.fetchall()
        connection.close()

        if not teams:
            QMessageBox.information(
                self.window,
                "Open Team",
                "No saved teams are available."
            )
            return

        team_names = [team[0] for team in teams]

        team_name, ok = QInputDialog.getItem(
            self.window,
            "Open Team",
            "Select a team:",
            team_names,
            0,
            False
        )

        if not ok:
            return

        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT players, value
            FROM teams
            WHERE name = ?
            """,
            (team_name,)
        )

        team = cursor.fetchone()
        connection.close()

        if team is None:
            QMessageBox.warning(
                self.window,
                "Open Team",
                "The selected team could not be found."
            )
            return

        player_names = [
            player.strip()
            for player in team[0].split(",")
            if player.strip()
        ]

        self.selected_players.clear()
        self.window.selectedPlayersList.clear()
        self.points_used = 0

        connection = self.get_connection()
        cursor = connection.cursor()

        for player in player_names:
            cursor.execute(
                """
                SELECT player, value, ctg
                FROM stats
                WHERE player = ?
                """,
                (player,)
            )

            player_data = cursor.fetchone()

            if player_data is None:
                connection.close()

                QMessageBox.warning(
                    self.window,
                    "Open Team",
                    f"Player '{player}' was not found in the database."
                )
                return

            player_name, value, category = player_data

            self.selected_players[player_name] = {
                "value": value,
                "category": category,
            }

            self.points_used += value

            self.window.selectedPlayersList.addItem(
                f"{player_name} - {value} points"
            )

            selected_item = self.window.selectedPlayersList.item(
                self.window.selectedPlayersList.count() - 1
            )

            selected_item.setData(
                Qt.UserRole,
                player_name
            )

            selected_item.setData(
                Qt.UserRole + 1,
                value
            )

            selected_item.setData(
                Qt.UserRole + 2,
                category
            )

        connection.close()

        self.team_name = team_name
        self.team_active = True

        self.update_points_display()
        self.set_selection_enabled(True)

        self.load_players_by_category(
            self.window.categoryComboBox.currentText()
        )

        QMessageBox.information(
            self.window,
            "Open Team",
            f"Team '{team_name}' opened successfully."
        )

    def evaluate_score(self):
        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM teams ORDER BY name"
        )

        teams = cursor.fetchall()

        if not teams:
            connection.close()

            QMessageBox.information(
                self.window,
                "Evaluate Score",
                "No saved teams are available."
            )
            return

        team_names = [team[0] for team in teams]

        team_name, ok = QInputDialog.getItem(
            self.window,
            "Evaluate Score",
            "Choose Team:",
            team_names,
            0,
            False
        )

        if not ok:
            connection.close()
            return

        team_cursor = connection.cursor()

        team_cursor.execute(
            """
            SELECT players
            FROM teams
            WHERE name = ?
            """,
            (team_name,)
        )

        team = team_cursor.fetchone()

        if team is None:
            connection.close()

            QMessageBox.warning(
                self.window,
                "Evaluate Score",
                "The selected team could not be found."
            )
            return

        player_names = [
            player.strip()
            for player in team[0].split(",")
            if player.strip()
        ]

        match_cursor = connection.cursor()

        match_cursor.execute(
            "SELECT DISTINCT player FROM match"
        )

        match_players = {
            row[0]
            for row in match_cursor.fetchall()
        }

        missing_players = [
            player
            for player in player_names
            if player not in match_players
        ]

        if missing_players:
            connection.close()

            QMessageBox.warning(
                self.window,
                "Evaluate Score",
                "Match data is missing for: "
                + ", ".join(missing_players)
            )
            return

        total_score = 0
        score_details = []

        for player in player_names:
            match_cursor.execute(
                """
                SELECT scored, faced, fours, sixes,
                       bowled, maiden, given, wkts,
                       catches, stumping, ro
                FROM match
                WHERE player = ?
                """,
                (player,)
            )

            row = match_cursor.fetchone()

            if row is None:
                continue

            (
                scored,
                faced,
                fours,
                sixes,
                bowled,
                maiden,
                given,
                wkts,
                catches,
                stumping,
                run_out,
            ) = row

            batting_score = int(scored / 2)

            if batting_score >= 50:
                batting_score += 5

            if batting_score >= 100:
                batting_score += 10

            if scored > 0 and faced > 0:
                strike_rate = scored / faced

                if 80 <= strike_rate < 100:
                    batting_score += 2

                if strike_rate >= 100:
                    batting_score += 4

            batting_score += fours
            batting_score += 2 * sixes

            bowling_score = wkts * 10

            if wkts >= 3:
                bowling_score += 5

            if wkts >= 5:
                bowling_score += 10

            if given > 0 and bowled > 0:
                economy_rate = 6 * given / bowled

                if economy_rate <= 2:
                    bowling_score += 10
                elif economy_rate <= 3.5:
                    bowling_score += 7
                elif economy_rate <= 4.5:
                    bowling_score += 4

            fielding_score = (
                catches + stumping + run_out
            ) * 10

            player_score = (
                batting_score
                + bowling_score
                + fielding_score
            )

            total_score += player_score

            score_details.append(
                f"{player}: {player_score}"
            )

        connection.close()

        details = "\n".join(score_details)

        QMessageBox.information(
            self.window,
            "Fantasy Score",
            f"Team: {team_name}\n"
            f"\nPlayer Scores:\n{details}\n"
            f"\nFinal Fantasy Score: {total_score}"
        )

    def save_team(self):
        if not self.team_active:
            QMessageBox.warning(
                self.window,
                "Save Team",
                "Create a new team before saving."
            )
            return

        player_count = len(self.selected_players)

        if player_count != REQUIRED_TEAM_SIZE:
            QMessageBox.warning(
                self.window,
                "Invalid Team",
                f"A team must contain exactly "
                f"{REQUIRED_TEAM_SIZE} players.\n"
                f"Currently selected: {player_count}"
            )
            return

        player_names = ",".join(self.selected_players.keys())

        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM teams WHERE name = ?",
            (self.team_name,)
        )

        existing_team = cursor.fetchone()

        if existing_team:
            connection.close()

            QMessageBox.warning(
                self.window,
                "Save Team",
                "A team with this name already exists."
            )
            return

        cursor.execute(
            """
            INSERT INTO teams (name, players, value)
            VALUES (?, ?, ?)
            """,
            (
                self.team_name,
                player_names,
                self.points_used,
            )
        )

        connection.commit()
        connection.close()

        QMessageBox.information(
            self.window,
            "Save Team",
            f"Team '{self.team_name}' saved successfully."
        )

    def run(self):
        self.window.show()
        sys.exit(self.app.exec_())


if __name__ == "__main__":
    application = FantasyCricketApp()
    application.run()
