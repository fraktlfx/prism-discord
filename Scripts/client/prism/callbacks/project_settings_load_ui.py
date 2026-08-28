from typing import Any

from prism_discord.client.prism.api import API
from prism_discord.client.prism.ui.load_custom_channel_settings import load_custom_channel_settings
from prism_discord.client.prism.ui.load_settings import load_settings
from prism_discord.client.prism.ui.settings_ui import SettingsUI
from prism_discord.client.discord.discord_config import DiscordConfig

pcore = None


def projectSettings_loadUI(core: Any, origin: Any):
    """
    Load the Discord UI in the project settings window.

    Args:
        core (Any): The core application object.
        origin (Any): The origin object (project settings window).
    """

    settings = SettingsUI(core)

    config = DiscordConfig(core).load_config(mode="studio")
    DiscordConfig(core).check_discord_studio_options(config)

    if API(core).is_studio_loaded():
        if (
            core.getPlugin("Studio").getStudioConfigPath() is None
            or core.getPlugin("Studio").isStudioActive() is False
        ):
            settings.create_discord_project_settings_ui(origin, settings=None)
            load_settings(core, origin, settings=None)
            load_custom_channel_settings(core, origin)
            return

        settings.create_discord_custom_channel_ui(origin, settings=None)
        load_custom_channel_settings(core, origin)

    else:
        settings.create_discord_project_settings_ui(origin, settings=None)
        load_settings(core, origin, settings=None)
        load_custom_channel_settings(core, origin)
