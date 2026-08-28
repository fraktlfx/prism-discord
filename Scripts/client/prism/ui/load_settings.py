import os
import json
import platform
import machineid
import webbrowser
from pathlib import Path

from prism_discord.client.prism.api import API
from prism_discord.client.prism.ui import InputDialog
from prism_discord.client.prism.utils import log_and_print

from prism_discord.client.discord.discord_config import DiscordConfig
from prism_discord.client.discord.api.get import get_current_guild_id as get_discord_guild_id
from prism_discord.client.discord.api.get import get_guild_roles
from prism_discord.server.controls import ServerControls

from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget, QDialog

pcore = None


def load_settings(core, origin, settings):
    global pcore
    pcore = core

    _set_options(origin)
    _connect_events(origin)


# -----------
# Set the Discord options in the studio/project settings window
# -----------
def _set_options(origin):
    # Check for the discord app and app-level tokens. Also check for the client id and client secret and assign them in the ui
    _check_token(origin)
    _check_client_id(origin)
    _check_client_secret(origin)

    # Add current methods for notifications and set the current method in the ui
    _add_notify_methods(origin)
    _check_notify_method(origin)

    # Add the current user pools for notifications and set the current user pool in the ui
    _add_notify_user_pools(origin)
    _check_notify_user_pool(origin)

    # Check the approvals options and the roles
    _check_approvals(origin)
    _check_approvals_update_status(origin)
    _check_approvals_role_status(origin)
    _check_approvals_role(origin)

    ServerControls(pcore).check_server_status(origin)
    _check_server_guild_name(origin)


# Connect the events in the studio/project settings window
def _connect_events(origin):
    origin.b_discord_app_token.clicked.connect(lambda _checked=False: _input_token(origin))
    origin.b_discord_client_id.clicked.connect(lambda _checked=False: _input_client_id(origin))
    origin.b_discord_client_secret.clicked.connect(
        lambda _checked=False: _input_client_secret(origin)
    )

    origin.cb_notify_user_pool.currentIndexChanged.connect(
        lambda index: _update_notify_user_pool(origin, index)
    )
    origin.cb_notify_method.currentIndexChanged.connect(
        lambda index: _update_notify_method(origin, index)
    )

    origin.b_server.clicked.connect(
        lambda _checked=False: ServerControls(pcore).toggle_server(origin)
    )
    origin.b_reset_server.clicked.connect(
        lambda: ServerControls(pcore).gui_reset_server_status(origin)
    )
    origin.chb_approvals.toggled.connect(lambda _checked: _approvals_toggle(origin))
    origin.chb_approvals_update_status.toggled.connect(
        lambda _checked: _approvals_update_status_toggle(origin)
    )
    origin.chb_role_status.toggled.connect(lambda _checked: _role_toggle(origin))
    origin.b_approvals_role.clicked.connect(
        lambda _checked=False: _handle_approvals_role_click(origin)
    )
    origin.b_discord_server_verify.clicked.connect(
        lambda _checked=False: _handle_guild_name_click(origin)
    )


# -----------
# Pop up a dialog to input the Discord API token
# -----------
def _input_token(origin):
    input_dialog = InputDialog(title="Enter your Discord App API Token")
    if input_dialog.exec_() == QDialog.Accepted:
        discord_token = input_dialog.get_input()
        origin.le_discord_app_token.setText(discord_token)

        # Save the token to the config file
        config = DiscordConfig(pcore).load_config(mode="studio")
        config["discord"]["tokens"]["app_token"] = discord_token
        DiscordConfig(pcore).save_config_setting(config, mode="studio")


def _input_client_id(origin):
    input_dialog = InputDialog(title="Enter your Discord Client ID")
    if input_dialog.exec_() == QDialog.Accepted:
        client_id = input_dialog.get_input()
        origin.le_discord_client_id.setText(client_id)

        # Save the client id to the config file
        config = DiscordConfig(pcore).load_config(mode="studio")
        config["discord"]["tokens"]["client_id"] = client_id
        DiscordConfig(pcore).save_config_setting(config, mode="studio")


def _input_client_secret(origin):
    input_dialog = InputDialog(title="Enter your Discord Client Secret")
    if input_dialog.exec_() == QDialog.Accepted:
        client_secret = input_dialog.get_input()
        origin.le_discord_client_secret.setText(client_secret)

        # Save the client secret to the config file
        config = DiscordConfig(pcore).load_config(mode="studio")
        config["discord"]["tokens"]["client_secret"] = client_secret
        DiscordConfig(pcore).save_config_setting(config, mode="studio")


# Check if the Discord Bot token is present in the pipeline configuration file
def _check_token(origin):
    try:
        token = API(pcore).get_app_token()

        if token == "":
            origin.le_discord_app_token.setPlaceholderText("Enter your Discord App Token --->")
        else:
            origin.le_discord_app_token.setText(token)

    except Exception as e:
        log_and_print(20, f"App token not found in the configuration: {e}")


# Check if the Discord Client ID is present in the pipeline configuration file
def _check_client_id(origin):
    try:
        client_id = API(pcore).get_client_id()

        if client_id == "":
            origin.le_discord_client_id.setPlaceholderText("Enter your Discord Client ID --->")
        else:
            origin.le_discord_client_id.setText(client_id)
    except Exception as e:
        log_and_print(20, f"Client ID not found in the configuration: {e}")


# Check if the Discord Client Secret is present in the pipeline configuration file
def _check_client_secret(origin):
    try:
        client_secret = API(pcore).get_client_secret()

        if client_secret == "":
            origin.le_discord_client_secret.setPlaceholderText(
                "Enter your Discord Client Secret --->"
            )
        else:
            origin.le_discord_client_secret.setText(client_secret)

    except Exception as e:
        log_and_print(20, f"Client Secret not found in the configuration: {e}")


# Add notification methods to the dropdown in the studio/project settings Discord window
def _add_notify_methods(origin):
    methods = ["Direct", "Channel"]

    origin.cb_notify_method.addItems(methods)


# Change the notification method in the studio/project settings Discord window
def _update_notify_method(origin, index):
    config = DiscordConfig(pcore).load_config("studio")

    config["discord"]["notifications"]["method"] = origin.cb_notify_method.currentText()

    DiscordConfig(pcore).save_config_setting(config, "studio")


# Check the notification method in the studio/project settings Discord window
def _check_notify_method(origin):
    try:
        notify_method = API(pcore).get_notify_user_method()

        if notify_method != "":
            origin.cb_notify_method.setCurrentText(notify_method)
        else:
            return

    except Exception as e:
        log_and_print(20, f"Notification method not found in the configuration: {e}")


# Add the user pools used for notifications to the dropdown in the studio/project settings Discord window
def _add_notify_user_pools(origin):
    user_pool = []
    # Disabling the Studio user pool for now until I set a better method for acquiring all studio Display Names
    # if pcore.getPlugin("Studio"):
    #     user_pool.append("Studio")
    user_pool.append("Channel")

    origin.cb_notify_user_pool.addItems(user_pool)


# Update the user pools used for notifications in the studio/project settings Discord window
def _update_notify_user_pool(origin, index):
    config = DiscordConfig(pcore).load_config("studio")

    config["discord"]["notifications"]["user_pool"] = origin.cb_notify_user_pool.currentText()

    DiscordConfig(pcore).save_config_setting(config, "studio")


# Check the method of notification to Discord users
def _check_notify_user_pool(origin):
    try:
        notify_user_pool = API(pcore).get_notify_user_pool()

        if notify_user_pool != "":
            origin.cb_notify_user_pool.setCurrentText(notify_user_pool)
        else:
            return

    except Exception as e:
        log_and_print(20, f"Notification user pool not found in the configuration: {e}")


# Toggle the server approvals in the project/studio settings window
def _approvals_toggle(origin):
    server_approvals = API(pcore).get_server_approvals()
    config = DiscordConfig(pcore).load_config(mode="studio")

    if server_approvals is False:
        config["discord"]["approvals"]["enabled"] = True

    if server_approvals is True:
        config["discord"]["approvals"]["enabled"] = False

    DiscordConfig(pcore).save_config_setting(config, mode="studio")


# Check the server approvals in the project/studio settings window
def _check_approvals(origin):
    try:
        server_approvals = API(pcore).get_server_approvals()

        if server_approvals is True:
            origin.chb_approvals.setChecked(True)
        else:
            origin.chb_approvals.setChecked(False)
    except Exception as e:
        log_and_print(20, f"Server approvals not found in the configuration: {e}")


# Toggle enabling update status on publishes
def _approvals_update_status_toggle(origin):
    update_status = API(pcore).get_approvals_update_status()
    config = DiscordConfig(pcore).load_config(mode="studio")

    if update_status is False:
        config["discord"]["approvals"]["update_status"] = True

    if update_status is True:
        config["discord"]["approvals"]["update_status"] = False

    DiscordConfig(pcore).save_config_setting(config, mode="studio")


# Check enabling update status on publishes
def _check_approvals_update_status(origin):
    update_status = API(pcore).get_approvals_update_status()

    if update_status is True:
        origin.chb_approvals_update_status.setChecked(True)
    else:
        origin.chb_approvals_update_status.setChecked(False)


# Toggle enabling the roles for Discord
def _role_toggle(origin):
    role_status = API(pcore).get_approvals_role_status()
    config = DiscordConfig(pcore).load_config(mode="studio")

    if role_status is False:
        config["discord"]["approvals"]["enable_roles"] = True
    if role_status:
        config["discord"]["approvals"]["enable_roles"] = False

    DiscordConfig(pcore).save_config_setting(config, mode="studio")


# Check whether the approvals role status is enabled
def _check_approvals_role_status(origin):
    role_status = API(pcore).get_approvals_role_status()

    if role_status:
        origin.chb_role_status.setChecked(True)
    else:
        origin.chb_role_status.setChecked(False)


def _handle_approvals_role_click(origin):
    if origin.b_approvals_role.text() == "Clear":
        _clear_approvals_role(origin)
        return

    _verify_approvals_role(origin)


def _set_approvals_role(origin: QWidget, verified: bool):
    plugin_directory = Path(__file__).resolve().parents[4]
    icon_name = "running.png" if verified else "not_verified.png"
    button_text = "Clear" if verified else "Verify"

    origin.b_approvals_role.setText(button_text)
    origin.le_approvals_role_action.setIcon(
        QIcon(os.path.join(plugin_directory, "Resources", icon_name))
    )


# Check the role that will be used in approvals
def _check_approvals_role(origin):
    role = API(pcore).get_approvals_role()

    if role != "":
        origin.le_approvals_role.setText(role)
        _set_approvals_role(origin, verified=True)
    else:
        origin.le_approvals_role.setPlaceholderText("Enter your Discord Approvals Role")
        _set_approvals_role(origin, verified=False)


def _verify_approvals_role(origin):
    input_role = origin.le_approvals_role.text()

    token = API(pcore).get_app_token()
    guild_id = API(pcore).get_current_guild_id()

    if token == "":
        pcore.popup("Please enter your Discord App Token before verifying the role.")
        log_and_print(40, "Discord App Token is missing. Cannot verify role.")
        return

    if guild_id == "":
        pcore.popup("Please select a Discord server before verifying the role.")
        log_and_print(40, "Discord server ID is missing. Cannot verify role.")
        return

    roles = get_guild_roles(token, guild_id)

    if len(roles) == 0:
        pcore.popup("No roles found for the selected Discord server.")
        log_and_print(20, "No roles found for the selected Discord server.")
        return

    for r in roles:
        if r["name"].lower() == input_role.lower():
            _set_approvals_role(origin, verified=True)

            # Save the role to the config file
            config = DiscordConfig(pcore).load_config(mode="studio")
            config["discord"]["approvals"]["role"] = input_role
            config["discord"]["approvals"]["role_id"] = r["id"]
            DiscordConfig(pcore).save_config_setting(config, mode="studio")

            return


def _clear_approvals_role(origin: QWidget):
    """
    Clears the approvals role from the config file and resets the verification status in the UI.

    Args:
        origin (QWidget): The QWidget that contains the approvals role input field and verify button, used to update the verification status in the UI.
    """
    origin.le_approvals_role.setText("")
    _set_approvals_role(origin, verified=False)

    config = DiscordConfig(pcore).load_config(mode="studio")
    config["discord"]["approvals"]["role"] = ""
    config["discord"]["approvals"]["role_id"] = ""
    DiscordConfig(pcore).save_config_setting(config, mode="studio")


def _handle_guild_name_click(origin: QWidget):
    if origin.b_discord_server_verify.text() == "Clear":
        _clear_guild_name(origin)
        return

    _verify_server_guild_name(origin)


def _set_guild_name(origin: QWidget, verified: bool):
    plugin_directory = Path(__file__).resolve().parents[4]
    icon_name = "running.png" if verified else "not_verified.png"
    button_text = "Clear" if verified else "Verify"

    origin.b_discord_server_verify.setText(button_text)
    origin.le_discord_server_name_action.setIcon(
        QIcon(os.path.join(plugin_directory, "Resources", icon_name))
    )


def _check_server_guild_name(origin: QWidget):
    guild_name = API(pcore).get_guild_name()

    if guild_name != "":
        origin.le_discord_server_name.setText(guild_name)
        _set_guild_name(origin, verified=True)
    else:
        origin.le_discord_server_name.setPlaceholderText("Enter your Discord Guild Name")
        _set_guild_name(origin, verified=False)


def _verify_server_guild_name(origin: QWidget):
    input_guild_name = origin.le_discord_server_name.text()

    token = API(pcore).get_app_token()

    if token == "":
        pcore.popup("Please enter your Discord App Token before verifying the guild name.")
        log_and_print(20, "Discord App Token is missing. Cannot verify guild name.")
        return

    else:
        guild_id = get_discord_guild_id(token, input_guild_name)

        if not guild_id:
            pcore.popup(
                f"Could not find guild '{input_guild_name}' with the provided token. Make sure the bot is a member of the guild and has the necessary permissions."
            )
            log_and_print(40, f"Guild '{input_guild_name}' not found for the provided token.")
            return

        _set_guild_name(origin, verified=True)

        config = DiscordConfig(pcore).load_config(mode="studio")
        config["discord"]["server"]["guild_name"] = input_guild_name
        config["discord"]["server"]["guild_id"] = guild_id

        DiscordConfig(pcore).save_config_setting(config, mode="studio")


def _clear_guild_name(origin: QWidget):
    """
    Clears the guild name from the config file and resets the verification status in the UI.

    Args:
        core (object): The PrismCore instance.
        origin (QWidget): The QWidget that contains the guild name input field and verify button, used to update the verification status in the UI.
    """
    origin.le_discord_server_name.setText("")
    _set_guild_name(origin, verified=False)

    config = DiscordConfig(pcore).load_config(mode="studio")
    config["discord"]["server"]["guild_name"] = ""
    config["discord"]["server"]["guild_id"] = ""
    DiscordConfig(pcore).save_config_setting(config, mode="studio")
