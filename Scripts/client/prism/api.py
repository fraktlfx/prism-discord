from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .ui import SignInDialog
from .utils.logging import log_and_print
from ..discord.discord_config import DiscordConfig
from ..discord.discord_login import DiscordLogin

from qtpy.QtWidgets import QDialog


@dataclass(frozen=True)
class _Configs:
    """
    Container for the three Discord configuration scopes.

    Prism-Discord stores settings in multiple scopes:
      - studio: shared studio-wide settings (tokens, approvals, etc.)
      - project: per-project settings (custom channel, etc.)
      - user: per-user settings (discord user id, username, etc.)
    """

    studio: Dict[str, Any]
    project: Dict[str, Any]
    user: Dict[str, Any]


class API:
    """
    Convenience API for reading/writing Prism-Discord configuration and user identity.

    This class centralizes access to Discord configuration files and small helper
    behaviors (e.g., prompting the user to sign in if their Discord identity is
    missing).

    Key design goals:
      - Avoid module-level global state: configs are cached per instance.
      - Minimize disk reads: configs are loaded once and cached, with an explicit
        `reload_configs()` method to refresh them after saving.
      - Keep existing call sites simple: preserve the existing "getter" methods.
    """

    def __init__(self, core: Any):
        """
        Initialize the API.

        Args:
            core: Prism core instance, used to access Prism plugins, global config,
                and paths required by the Discord plugin.

        Notes:
            Configs are loaded lazily and cached on first access. If you write
            a config and want the API to reflect changes immediately, call
            `reload_configs()`.
        """
        self.core = core
        self._cfg = DiscordConfig(core)
        self._configs: Optional[_Configs] = None

    # -------------------------------------------------------------------------
    # Config loading / caching
    # -------------------------------------------------------------------------

    def _load_configs(self) -> _Configs:
        """
        Load and cache studio/project/user configs.

        Returns:
            A `_Configs` instance containing the loaded configuration dicts.

        Notes:
            If any config does not exist or returns `None`, it will be treated as
            an empty dict.
        """
        if self._configs is not None:
            return self._configs

        studio = self._cfg.load_config("studio") or {}
        project = self._cfg.load_config("project") or {}
        user = self._cfg.load_config("user") or {}

        self._configs = _Configs(studio=studio, project=project, user=user)
        return self._configs

    def reload_configs(self) -> None:
        """Invalidate cached configs so subsequent access reloads from disk."""
        self._configs = None

    @property
    def studio_config(self) -> Dict[str, Any]:
        """Studio-level configuration dictionary."""
        return self._load_configs().studio

    @property
    def project_config(self) -> Dict[str, Any]:
        """Project-level configuration dictionary."""
        return self._load_configs().project

    @property
    def user_config(self) -> Dict[str, Any]:
        """User-level configuration dictionary."""
        return self._load_configs().user

    # -------------------------------------------------------------------------
    # Prism integration
    # -------------------------------------------------------------------------

    def is_studio_loaded(self):
        """
        Check whether the Prism Studio plugin is loaded.

        Returns:
            The Studio plugin instance if loaded, otherwise `None`.
        """
        return self.core.getPlugin("Studio")

    def get_current_project(self) -> str:
        """
        Get the current project name, considering any custom Discord channel override.

        Returns:
            The current project name (lowercase) or the configured custom channel
            name if one is set.
        """
        custom_channel = self.get_notify_custom_channel()
        if not custom_channel:
            project = self.core.getConfig(
                "globals", "project_name", configPath=self.core.prismIni
            ).lower()
            return project
        return custom_channel

    def get_project_manager(self) -> str:
        """
        Get the project manager's name from the current project configuration.

        Returns:
            manager (str): The project manager's name if set; otherwise an empty string.
        """
        try:
            manager = self.core.getConfig("prjManagement", "manager", configPath=self.core.prismIni)
        except Exception as e:
            print(f"Error retrieving project manager from config: {e}")
            return ""

        return manager

    def get_media_status_list(self) -> list:
        """
        Get a list of media statuses from the current project configuration.

        Returns:
            statuses (list): List of media statuses with their abbreviations if set; otherwise an empty list.
        """
        try:
            if self.core.getPlugin("ProjectManagement") is None:
                log_and_print(
                    20, "ProjectManagement plugin not found. Returning empty media status list."
                )
                return []
            status_list_dict = self.core.getConfig(
                "prjManagement", "prism_status", configPath=self.core.prismIni
            )
            status_list = []
            for s in status_list_dict:
                status = {}
                if s.get("media") is True:
                    status["name"] = s.get("name", "")
                    status["abbreviation"] = s.get("abbreviation", "")
                    status_list.append(status)

            return status_list

        except Exception as e:
            log_and_print(40, f"Error retrieving media status list from config: {e}")
            return []

    def get_version_folder(self, file_path: str) -> Path:
        """
        Given the first file of a prism sequence, determine the correct version folder.
        Handles:
        - v0005 (mp4)
        - v0005 (mov)
        - v0005 (proxy)
        - v0005
        - render cases where the version folder is one level up
        Works on Windows and Linux.
        """
        p = Path(file_path).resolve()
        p = Path(str(p).replace("\\", "/"))
        print(f"Resolving version folder for file: {p}")

        parent = p.parent
        grandparent = parent.parent

        def is_version(name: str) -> bool:
            return name.startswith("v") and name[1:].isdigit()

        if is_version(parent.name):
            return parent

        if "(" in parent.name and parent.name.endswith(")"):
            cleaned = parent.name.split(" ")[0]
            if is_version(cleaned):
                return parent.with_name(cleaned)

        if is_version(grandparent.name):
            return grandparent

        if "(" in grandparent.name and grandparent.name.endswith(")"):
            cleaned = grandparent.name.split(" ")[0]
            if is_version(cleaned):
                return grandparent.with_name(cleaned)

        return parent

    # -------------------------------------------------------------------------
    # Discord tokens / IDs
    # -------------------------------------------------------------------------

    def get_user_access_token(self) -> str:
        """
        Get the Discord user access token from the user configuration.

        Returns:
            The Discord user access token if set; otherwise an empty string.
        """
        user_data = self.user_config
        discord = user_data.get("discord", {})
        return discord.get("user_token", "")

    def get_app_token(self) -> str:
        """
        Get Discord Bot Access Token from the studio configuration.

        Returns:
            The Discord Bot Access Token.
        """
        return self.studio_config["discord"]["tokens"]["app_token"]

    def get_client_id(self) -> str:
        """
        Get Discord Client ID from the studio configuration.

        Returns:
            The Discord Client ID.
        """
        return self.studio_config["discord"]["tokens"]["client_id"]

    def get_client_secret(self) -> str:
        """
        Get Discord Client Secret from the studio configuration.

        Returns:
            The Discord Client Secret.
        """
        return self.studio_config["discord"]["tokens"]["client_secret"]

    def get_prism_discord_username(self) -> str:
        """
        Return the Discord username for the current user.

        If the username and user_id are missing, this prompts the user to sign in
        via Discord OAuth and persists the result into the user config.

        Returns:
            The Discord username if available or successfully retrieved; otherwise
            an empty string.
        """
        user_data = self.user_config
        discord = user_data.get("discord", {})

        username = discord.get("username", "")
        user_id = discord.get("user_id", "")

        if username and user_id:
            return username

        def login():
            return DiscordLogin(self.get_client_id(), self.get_client_secret()).login()

        dlg = SignInDialog(login)
        if dlg.exec_() != QDialog.Accepted or not getattr(dlg, "result_user", None):
            return ""

        discord_user = dlg.result_user
        discord["username"] = discord_user.get("name", "")
        discord["user_id"] = discord_user.get("id", "")
        user_data["discord"] = discord

        self._cfg.save_config_setting(user_data, "user")
        self.reload_configs()

        return discord["username"]

    def get_prism_discord_user_id(self) -> Optional[str]:
        """
        Get Discord User ID from the user configuration.

        Returns:
            The Discord user ID if set; otherwise `None`.
        """
        user_data = self.user_config
        discord = user_data.get("discord", {})
        user_id = discord.get("user_id") or ""
        return user_id or None

    def get_prism_discord_user_avatar(self) -> Optional[str]:
        """
        Get Discord User Avatar from the user configuration.

        Returns:
            The Discord user avatar if set; otherwise `None`.
        """
        user_data = self.user_config
        discord = user_data.get("discord", {})
        user_avatar = discord.get("user_avatar") or ""
        return user_avatar or None

    def get_discord_user_id(self, username: str, guild_members: List[Dict[str, Any]]):
        """
        Get a Discord user ID from a list of channel users by display name.

        Args:
            username: Discord display name to match against each user's "nickname" or "global_name".
            guild_members: List of Discord users (dicts), each expected to include keys
                like "display_name" and "id".

        Returns:
            Discord user ID if found, otherwise `None`.
        """
        for user in guild_members:
            if user.get("nickname") is None:
                if username == user.get("name", ""):
                    return user["id"]

            else:
                if username == user.get("name", ""):
                    return user.get("id")

        return None

    def get_current_guild_id(self) -> str:
        """
        Get Discord Guild ID from the studio configuration.

        Returns:
            The Discord Guild ID.
        """
        return self.studio_config["discord"]["server"]["guild_id"]

    # -------------------------------------------------------------------------
    # Notifications / approvals / server settings
    # -------------------------------------------------------------------------

    def get_notify_user_method(self) -> str:
        """
        Get Discord notification method from studio config.

        Returns:
            Notification method string.
        """
        return self.studio_config["discord"]["notifications"]["method"]

    def get_notify_user_pool(self) -> str:
        """
        Get Discord notification user pool from studio config.

        Returns:
            User pool string.
        """
        return self.studio_config["discord"]["notifications"]["user_pool"]

    def get_notify_custom_channel(self) -> str:
        """
        Get custom Discord notification channel from project config.

        Returns:
            Custom channel name, or an empty string if not set.
        """
        return self.project_config["discord"]["custom"]["channel"]

    def get_notify_custom_channel_id(self) -> str:
        """
        Get the custom Discord channel id.

        Returns:
            Custom channel id, or an empty string if not set.
        """
        return self.project_config["discord"]["custom"]["channel_id"]

    def get_server_approvals(self) -> bool:
        """
        Get whether approvals are enabled.

        Returns:
            True if approvals are enabled, False otherwise.
        """
        return self.studio_config["discord"]["approvals"]["enabled"]

    def get_approvals_role_status(self) -> bool:
        """
        Get whether approvals use Discord roles.

        Returns:
            True if using roles, False otherwise.
        """
        return self.studio_config["discord"]["approvals"]["enable_roles"]

    def get_approvals_update_status(self) -> bool:
        """
        Get whether the plugin should update media status to "In Progress" or "To Review" on publish.

        Returns:
            True if the plugin should update media status, False otherwise.
        """
        return self.studio_config["discord"]["approvals"]["update_status"]

    def get_approvals_role(self) -> str:
        """
        Get Discord role id used for approvals.

        Returns:
            Role id string.
        """
        return self.studio_config["discord"]["approvals"]["role"]

    def get_server_status(self) -> str:
        """
        Get Discord server status from studio config.

        Returns:
            Server status string.
        """
        return self.studio_config["discord"]["server"]["status"]

    def get_server_machine(self) -> str:
        """
        Get Discord server machine name from studio config.

        Returns:
            Machine name string.
        """
        return self.studio_config["discord"]["server"]["machine"]

    def get_server_pid(self) -> str:
        """
        Get Discord server process id from studio config.

        Returns:
            PID string.
        """
        return self.studio_config["discord"]["server"]["pid"]

    def get_guild_name(self) -> str:
        """
        Get Discord guild name from studio config.

        Returns:
            Guild name string.
        """
        return self.studio_config["discord"]["server"]["guild_name"]

    # -------------------------------------------------------------------------
    # Message helpers
    # -------------------------------------------------------------------------

    def get_render_message(
        self, discord_user: str, seq: str, shot: str, product: str, sender: str
    ) -> str:
        """
        Generate a Discord message for render notification.

        Args:
            discord_user: Discord user ID of the recipient.
            seq: Sequence identifier.
            shot: Shot identifier.
            product: Product being rendered.
            sender: Discord user ID of the sender.

        Returns:
            A Discord-formatted message string.
        """
        import random

        roll = random.randint(0, 100)
        if roll == 90:
            return (
                f"Dearest <@{discord_user}>,\n"
                f"I bring you tidings of the utmost importance! The {product} render for "
                f"Shot `{shot}` in the enchanting Sequence `{seq}` has begun. "
                f"Courtesy of the illustrious <@{sender}>, of course. "
                f"May the pixels align in harmonious perfection!\n"
                "Yours in cinematic anticipation,\n"
                "Moira Rose"
            )

        if roll == 100:
            return (
                f"<@{discord_user}>\n"
                f"`{product}`/`{seq}`/`{shot}`\n"
                "<https://media3.giphy.com/media/v1.Y2lkPTc5MGI3NjExeW4xNGl1dGxtMWY5d2tsMTBuYXc3enYza3FkNnpoZDNoYWlremh5NSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/SSiwN19NtD1xUAikqf/giphy.gif>"
            )

        return f"Heads up <@{discord_user}>!\n A new version of `{product}` for `{seq}`/`{shot}` is on the way!"
