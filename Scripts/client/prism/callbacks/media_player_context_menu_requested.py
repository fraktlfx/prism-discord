import os
import json
import webbrowser
from pathlib import Path

from ..api import API
from ..ui import AdditionalInfoDialog
from ..utils import log_and_print

from ...discord.api import get_channel_id
from ...discord.publish import Publish

from qtpy.QtWidgets import QWidget, QAction, QDialog, QMenu
from pprint import pprint


def mediaPlayerContextMenuRequested(core: object, origin: QWidget, menu: QMenu):
    """
    Add "Publish to Discord" option to the media player's context menu.

    Args:
        core (object): The core application object.
        origin (QWidget): The origin object requesting the context menu.
        menu (QMenu): The context menu object to which the option will be added.
    """
    if not type(origin.origin).__name__ == "MediaBrowser":
        return

    pluginDirectory = Path(__file__).resolve().parents[4]
    iconPath = os.path.join(pluginDirectory, "Resources", "discord-mark-blue.svg")
    icon = core.media.getColoredIcon(iconPath)

    file = origin.seq[0]

    version_folder = API(core).get_version_folder(file)
    versioninfo = version_folder / "versioninfo.json"

    if not versioninfo.exists():
        log_and_print(
            30, f"Versioninfo.json not found at {versioninfo}. Creating one with empty values."
        )

        versioninfo_data = "{}"
        with open(versioninfo, "w", encoding="utf-8") as f:
            f.write(versioninfo_data)

    state_data = {
        "project": API(core).get_current_project(),
        "state_type": "Media",
        "ui": "Media",
        "app": "Standalone",
        "versioninfo": versioninfo,
    }

    with open(versioninfo, "r", encoding="utf-8") as f:
        data = json.load(f)

    log_and_print(20, f"Initial state data: {state_data}")

    if "discord" not in data:
        action = QAction("Publish to Discord", origin)
        action.triggered.connect(
            lambda: _get_comments(
                core=core,
                file=file,
                state_data=state_data,
            )
        )
    else:
        action = QAction("View in Discord", origin)
        action.triggered.connect(
            lambda: _view_in_discord(core=core, state_data=state_data, data=data)
        )

    menu.insertAction(menu.actions()[-1], action)
    action.setIcon(icon)


def _get_comments(core: object, file: str, state_data: dict):
    """
    Open a dialog to get additional comments and status before publishing to Discord.

    Args:
        core (object): The core application object.
        file (str): The file path to be published.
        state_data (dict): The state data dictionary to be updated with comments and status.
    """
    # This is only here to check if the Discord App has already gotten their data
    API(core).get_prism_discord_username()

    # -----------
    # Open a dialog to get additional comments and status before publishing to Discord. Then add it to the state data
    # -----------
    info_dialog = AdditionalInfoDialog(core)
    if info_dialog.exec_() == QDialog.Accepted:
        comment = info_dialog.get_comments()
        state_data["comments"] = comment

        if API(core).get_server_approvals():
            status = info_dialog.get_status()
            state_data["status"] = status
            log_and_print(20, f"Server approvals enabled, status set to: {status}")
        else:
            state_data["status"] = None
            log_and_print(20, "Server approvals not enabled, status set to None.")

        info_dialog.close()

    else:
        log_and_print(20, "Additional info dialog canceled by user.")
        info_dialog.close()
        return

    # -----------
    # Finally, call the publish_to_discord function with the output path and the constructed state data to begin the publishing process.
    # -----------
    Publish(core).publish_to_discord(file, state_data)


def _view_in_discord(core: object, state_data: dict, data: dict):
    """
    Open the published file in Discord using the timestamp to generate a permalink and open a web browser/Discord app to the location.
    Args:
        core (object): The core application object.
        state_data (dict): The state data dictionary containing project information.
        data (dict): The data loaded from versioninfo.json containing Discord information.
    """
    token = API(core).get_app_token()
    guild_id = API(core).get_current_guild_id()
    project = state_data["project"]
    channel_id = get_channel_id(token=token, guild_id=guild_id, current_project=project)
    message_id = data["discord"]["id"]

    permalink = f"https://discord.com/channels/{guild_id}/{channel_id}/{message_id}"
    log_and_print(20, f"Opening Discord permalink: {permalink}")

    webbrowser.open(permalink)
