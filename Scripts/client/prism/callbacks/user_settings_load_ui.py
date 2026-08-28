from prism_discord.client.prism.api import API
from prism_discord.client.prism.ui.settings_ui import SettingsUI
from prism_discord.client.discord.discord_config import DiscordConfig
from prism_discord.client.discord.discord_login import DiscordLogin
from prism_discord.client.discord.api.post import post_signout_discord

from qtpy.QtWidgets import QWidget

_discord_login_in_progress = False


def userSettings_loadUI(core: object, origin: QWidget):
    """
    Load the Discord UI in the user settings window.

    Args:
        core (object): The core application object.
        origin (QWidget): The origin object (user settings window).
    """

    SettingsUI(core).create_user_settings_ui(origin)

    if not hasattr(origin, "_slot_discord_signin"):
        origin._slot_discord_signin = lambda: _discord_signin(core, origin)

    if not hasattr(origin, "_slot_discord_signout"):
        origin._slot_discord_signout = lambda: _discord_signout(core, origin)

    if not hasattr(origin, "_discord_auth_connected"):
        origin.b_discord_signin.clicked.connect(origin._slot_discord_signin)
        origin.b_discord_signout.clicked.connect(origin._slot_discord_signout)
        origin._discord_auth_connected = True

    _check_username(core, origin)


def _set_auth_button_state(origin: QWidget, signed_in: bool, username: str = ""):
    """
    Set auth button signal connections and UI state.

    Args:
        origin (QWidget): The origin object (user settings window).
        signed_in (bool): Whether user is signed in.
        username (str): Discord username to display when signed in.
    """

    if signed_in:
        origin.b_discord_signin.setText(f"Signed in as {username}")
        origin.b_discord_signin.setEnabled(False)
        origin.b_discord_signout.setVisible(True)
        origin.b_discord_signout.setEnabled(True)
    else:
        origin.b_discord_signin.setText("Sign in with Discord")
        origin.b_discord_signin.setEnabled(True)
        origin.b_discord_signout.setVisible(False)


def _check_username(core: object, origin: QWidget):
    """
    Check and set the Discord display name in the user settings window.

    Args:
        core (object): The core application object.
        origin (QWidget): The origin object (user settings window).
    """

    user_data = DiscordConfig(core).load_config("user")

    if "discord" not in user_data:
        user_data["discord"] = {}
    if "username" not in user_data["discord"]:
        user_data["discord"]["username"] = ""
    if "user_id" not in user_data["discord"]:
        user_data["discord"]["user_id"] = ""
    if "user_token" not in user_data["discord"]:
        user_data["discord"]["user_token"] = ""
    if "user_avatar" not in user_data["discord"]:
        user_data["discord"]["user_avatar"] = ""

    username = user_data["discord"].get("username") or ""
    user_id = user_data["discord"].get("user_id") or ""
    user_avatar = user_data["discord"].get("user_avatar") or ""

    if user_id:
        _set_auth_button_state(origin, signed_in=True, username=username)
    else:
        _set_auth_button_state(origin, signed_in=False)

    DiscordConfig(core).save_config_setting(user_data, "user")


def _discord_signin(core: object, origin: QWidget):
    """
    Handle the Discord sign-in process from the user settings window.

    Args:
        core (object): The core application object.
        origin (QWidget): The origin object (user settings window).
    """

    global _discord_login_in_progress

    if _discord_login_in_progress:
        return

    _discord_login_in_progress = True

    try:
        client_id = API(core).get_client_id()
        client_secret = API(core).get_client_secret()

        if not client_id or not client_secret:
            core.popup(
                "Discord client ID or secret are not configured in the settings. Please set them up and then try again."
            )
            return

        discord_user = DiscordLogin(client_id, client_secret).login()
        if not discord_user:
            return

        user_id = discord_user.get("id")
        username = discord_user.get("username") or ""
        user_avatar = discord_user.get("avatar") or ""
        user_token = discord_user.get("token")
        refresh_token = discord_user.get("refresh_token")

        if not user_id:
            core.popup("Discord sign-in failed: no user id returned.")
            return
        print(
            "Acquired User ID: ",
            user_id,
            " || Acquired Display Name: ",
            username,
            " || Acquired Token: ",
            user_token,
            " || Acquired Avatar: ",
            user_avatar,
        )

        user_data = DiscordConfig(core).load_config("user")
        if "discord" not in user_data:
            user_data["discord"] = {}
        user_data["discord"]["user_id"] = user_id
        user_data["discord"]["username"] = username
        user_data["discord"]["user_token"] = user_token
        user_data["discord"]["refresh_token"] = refresh_token
        user_data["discord"]["user_avatar"] = user_avatar

        print("Saving user info to config")
        DiscordConfig(core).save_config_setting(user_data, "user")

        print("Setting Sign-in with Discord button text to Signed in as " + username)
        _set_auth_button_state(origin, signed_in=True, username=username)

    finally:
        _discord_login_in_progress = False


def _discord_signout(core: object, origin: QWidget):
    """
    Handle the Discord sign-out process from the user settings window.

    Args:
        core (object): The core application object.
        origin (QWidget): The origin object (user settings window).
    """

    user_access_token = API(core).get_user_access_token()
    client_id = API(core).get_client_id()
    client_secret = API(core).get_client_secret()
    post_signout_discord(user_access_token, client_id, client_secret)

    user_data = DiscordConfig(core).load_config("user")
    if "discord" not in user_data:
        user_data["discord"] = {}
    user_data["discord"]["user_id"] = ""
    user_data["discord"]["username"] = ""
    user_data["discord"]["user_avatar"] = ""
    user_data["discord"]["user_token"] = ""
    user_data["discord"]["refresh_token"] = ""

    print("Clearing user info from config")
    DiscordConfig(core).save_config_setting(user_data, "user")

    print("Setting Sign-in with Discord button text to Sign in with Discord")
    _set_auth_button_state(origin, signed_in=False)

    core.popup("You have been signed out of Discord.", title="Discord")
