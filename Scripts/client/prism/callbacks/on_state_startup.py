from prism_discord.client.prism.api import API
from prism_discord.client.prism.ui.state_manager_ui import StateManagerUI
from prism_discord.client.prism.utils import log_and_print
from prism_discord.client.discord.api import get_guild_members

from qtpy.QtCore import Qt
from qtpy.QtWidgets import QGroupBox, QVBoxLayout


def onStateStartup(core: object, state: object):
    """
    Add Discord publishing options to the State Manager on startup.

    Args:
        core (object): The core application object.
        state (object): The state object in the State Manager.
    """

    # Add Discord publishing options to the State Manager
    if state.className == "Playblast":
        lo = state.gb_playblast.layout()
    elif state.className == "ImageRender":
        lo = state.gb_imageRender.layout()
    elif state.className == "Export":
        if core.appPlugin.pluginName == "Houdini":
            lo = state.gb_general.layout()
        else:
            lo = state.gb_export.layout()
    else:
        return

    if core.appPlugin.pluginName == "Nuke":
        return

    if not hasattr(state, "gb_discord"):
        state.gb_discord = QGroupBox()
        state.gb_discord.setTitle("Discord")
        state.gb_discord.setCheckable(True)
        state.gb_discord.setChecked(False)
        state.gb_discord.setObjectName("gb_discord")
        state.gb_discord.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        lo_discord_group = QVBoxLayout()
        lo_discord_group.setContentsMargins(-1, 15, -1, -1)
        state.gb_discord.setLayout(lo_discord_group)

        state.gb_discord.toggled.connect(
            lambda toggled: _create_discord_submenu(core, toggled, state)
        )
        state.gb_discord.toggled.connect(lambda toggled: state.stateManager.saveStatesToScene())

        lo.addWidget(state.gb_discord)


def _create_discord_submenu(core: object, toggled: bool, state: object):
    """
    Create the Discord submenu in the State Manager when toggled.

    Args:
        core (object): The core application object.
        toggled (bool): The toggled state of the Discord group box.
        state (object): The state object in the State Manager.
    """

    try:
        # If the group box is toggled on
        if toggled:
            if not hasattr(state, "cb_discordUserPool"):
                StateManagerUI(core).createStateManagerDiscordUI(state)
                _populate_user_pool(core, state)
        else:
            layout = state.gb_discord.layout()
            StateManagerUI(core).removeCleanupLayout(layout, "lo_discord_publish", state)
            StateManagerUI(core).removeCleanupLayout(layout, "lo_discord_notify", state)
            if API(core).get_server_approvals() == "True":
                StateManagerUI(core).removeCleanupLayout(layout, "lo_discord_approvals", state)

    except Exception as e:
        print(f"Error creating Discord submenu: {e}")


def _populate_user_pool(core: object, state: object):
    """
    Populate the Discord user pool dropdown in the State Manager.

    Args:
        core (object): The core application object.
        state (object): The state object in the State Manager.
    """

    try:
        token = API(core).get_app_token()
        guild_members = get_guild_members(token=token, guild_id=API(core).get_current_guild_id())
        print(f"Retrieved guild members: {guild_members}")

        users = []
        for member in guild_members:
            users.append(member["name"])

        state.cb_discordUserPool.addItems(users)

    except Exception as e:
        print(f"Failed to populate user pool: {e}")
