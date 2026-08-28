from typing import Any

from prism_discord.client.prism.ui import DiscordStudioPathNotFound
from prism_discord.client.prism.ui.load_settings import load_settings
from prism_discord.client.prism.ui.settings_ui import SettingsUI


def studioSettings_loadSettings(core: Any, origin: Any, settings: Any):
    """
    Load the Discord UI in the studio settings window.

    Args:
        core (Any): The core application object.
        origin (Any): The origin object (studio settings window).
        settings (Any): The settings UI object.
    """

    settings = SettingsUI(core)

    if core.getPlugin("Studio").getStudioConfigPath() is None:
        DiscordStudioPathNotFound().exec_()
        return

    if core.getPlugin("Studio").isStudioActive() is False:
        return

    settings.create_discord_studio_settings_ui(origin, settings)
    load_settings(core, origin, settings)
