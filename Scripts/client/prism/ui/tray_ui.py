import os
import socket
from pathlib import Path

from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QAction, QMenu


class TrayUI:
    def __init__(self):
        pass

    # Create the Tray UI for the Discord Server
    def create_tray_discord_ui(self, menu, server_status, server_machine):
        self.discord_menu = QMenu(f"Discord Server")

        plugin_directory = Path(__file__).resolve().parents[4]
        self.discord_icon = QIcon(os.path.join(plugin_directory, "Resources", "discord-mark-blue.svg"))
        self.discord_menu.setIcon(self.discord_icon)

        self.status_server_action = QAction(server_status)

        if server_status == "Running":
            self.discord_server_running_icon = QIcon(
                os.path.join(plugin_directory, "Resources", "running.png")
            )
            self.status_server_action.setIcon(self.discord_server_running_icon)
        elif server_status == "Not running":
            self.discord_server_stopped_icon = QIcon(
                os.path.join(plugin_directory, "Resources", "stopped.png")
            )
            self.status_server_action.setIcon(self.discord_server_stopped_icon)
        else:
            raise RuntimeError(f"Unknown server status: {server_status}")

        self.stop_server_action = QAction("Stop Server")
        self.start_server_action = QAction("Start Server")

        if server_status == "Running" and server_machine == socket.gethostname():
            self.stop_server_action.setEnabled(True)
            self.start_server_action.setEnabled(False)
        elif server_status == "Not running":
            self.stop_server_action.setEnabled(False)
            self.start_server_action.setEnabled(True)
        else:
            raise RuntimeError(f"Unknown server status: {server_status}")

        self.discord_menu.addAction(self.status_server_action)
        self.discord_menu.addAction(self.start_server_action)
        self.discord_menu.addAction(self.stop_server_action)

        tray_actions = menu.actions()[0]
        menu.insertMenu(tray_actions, self.discord_menu)
