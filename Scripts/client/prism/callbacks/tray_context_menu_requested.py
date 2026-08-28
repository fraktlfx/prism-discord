import os
import socket
from pathlib import Path
from typing import Any

from prism_discord.client.prism.ui import ServerNonWarning
from prism_discord.client.prism.ui.tray_ui import TrayUI
from prism_discord.client.discord.discord_config import DiscordConfig
from qtpy.QtGui import QIcon
from prism_discord.server.controls import ServerControls


class TrayContextMenuRequested:
    """
    Add Discord server controls to the system tray context menu.

    Args:
        core (Any): The core application object.
        origin (Any): The origin object requesting the context menu.
        menu (Any): The context menu object to which Discord options will be added.
    """

    def __init__(self, core: Any):
        self.core = core
        self.tray_ui: TrayUI | None = None
        self.plugin_directory = Path(__file__).resolve().parents[4]

    def __call__(self, origin: Any, menu: Any):
        config = DiscordConfig(self.core).load_config(mode="studio")
        DiscordConfig(self.core).check_discord_studio_options(config)

        server_status = config["discord"]["server"].get("status")
        server_machine = config["discord"]["server"].get("machine")

        # Set the server status in the tray to "Not running" if it is empty
        if server_status == "":
            server_status = "Not running"

        if server_machine == "":
            server_machine = "N/A"

        # Create the tray menu items
        self.tray_ui = TrayUI()
        self.tray_ui.create_tray_discord_ui(menu, server_status, server_machine)

        self._set_tray_display_state(running=(server_status == "Running"))

        self.tray_ui.start_server_action.triggered.connect(self._toggle_from_tray)
        self.tray_ui.stop_server_action.triggered.connect(self._toggle_from_tray)

    def _toggle_from_tray(self):
        if self.tray_ui is None:
            return

        config = DiscordConfig(self.core).load_config(mode="studio")
        server_status = config["discord"]["server"].get("status")
        server_machine = config["discord"]["server"].get("machine")
        if server_status == "Running":
            if server_machine == socket.gethostname():
                ServerControls(self.core).stop_server()
                self._set_tray_display_state(running=False)
            else:
                ServerNonWarning().exec_()
        else:
            ServerControls(self.core).start_server()
            self._set_tray_display_state(running=True)

    def _set_tray_display_state(self, *, running: bool):
        if self.tray_ui is None:
            return

        stop_action = self.tray_ui.stop_server_action
        start_action = self.tray_ui.start_server_action
        status_action = self.tray_ui.status_server_action

        if running:
            stop_action.setEnabled(True)
            start_action.setEnabled(False)
            status_action.setText("Running")
            status_action.setIcon(
                QIcon(os.path.join(self.plugin_directory, "Resources", "running.png"))
            )
        else:
            stop_action.setEnabled(False)
            start_action.setEnabled(True)
            status_action.setText("Not running")
            status_action.setIcon(
                QIcon(os.path.join(self.plugin_directory, "Resources", "stopped.png"))
            )
