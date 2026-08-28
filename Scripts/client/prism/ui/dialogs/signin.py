from pathlib import Path

from qtpy.QtCore import Qt
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout


class SignInDialog(QDialog):
    """
    Dialog that lets the user 'Sign in with Discord'. On success, it writes
    user_id / username into the user config and closes with Accepted.
    """

    def __init__(self, login, parent=None):
        super().__init__(parent)
        self.login = login
        self.result_user = None

        plugin_directory = Path(__file__).resolve().parents[5]
        discord_icon = str(plugin_directory / "Resources" / "discord-mark-blue.svg")

        self.setWindowTitle("Discord")
        self.setWindowIcon(QIcon(discord_icon))
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Button
        self.b_discord_signin = QPushButton("Sign in with Discord", self)
        self.b_discord_signin.setIcon(QIcon(discord_icon))
        self.b_discord_signin.setFixedHeight(44)
        self.b_discord_signin.setMinimumWidth(260)
        self.b_discord_signin.setCursor(Qt.PointingHandCursor)
        self.b_discord_signin.setStyleSheet(
            """
            QPushButton {
                color: #ffffff;
                background-color: #5865F2;
                border: 0;
                border-radius: 6px;
                font-size: 16px;
                font-weight: 600;
                padding: 0 16px;
            }
            QPushButton:hover   { background-color: #4752C4; }
            QPushButton:pressed { background-color: #363E9B; }
            QPushButton:disabled { background-color: #5865F2; color: #ffffff; opacity: 0.6; }
        """
        )

        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(self.b_discord_signin)
        row.addStretch()
        layout.addLayout(row)

        self.status = QLabel("", self)
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)
        layout.addStretch()

        self.b_discord_signin.clicked.connect(self._on_signin_clicked)

    def _on_signin_clicked(self):
        try:
            user = self.login()
            if not user:
                QMessageBox.warning(self, "Discord", "Sign-in was cancelled or failed.")
                return
            self.result_user = user
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Discord Sign-in Error", str(e))
