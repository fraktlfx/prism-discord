import os

from prism_discord.client.prism.api import API
from prism_discord.client.prism.utils import log_and_print
from prism_discord.client.discord.api import (
    get_guild_members,
    post_send_direct_message,
    post_send_channel_message,
)


def notify_before_publish(core: object, notify_user: str, product: str):
    """
    Handle the common notification setup logic.

    Args:
        core (object): The core application object
        notify_user (str): Display name of the user to notify
        product (str): Name of the product being rendered
    """
    try:
        token = API(core).get_app_token()
    except Exception as e:
        log_and_print(
            40,
            f"Failed to retrieve the Discord App token. Please check your plugin configuration. Error: {e}",
        )
        return

    local_user = API(core).get_prism_discord_username()
    local_user_id = API(core).get_prism_discord_user_id()

    guild_id = API(core).get_current_guild_id()
    guild_members = get_guild_members(token=token, guild_id=guild_id)
    for member in guild_members:
        if member["name"] == notify_user:
            discord_recipient = member["id"]
            break

    _notify_discord_user(
        core=core,
        token=token,
        discord_recipient=discord_recipient,
        product=product,
        discord_sender=local_user_id,
    )


def _notify_discord_user(
    core: object,
    token: str,
    discord_recipient: str,
    product: str,
    discord_sender: str,
):
    """
    Notify the discord user about new render/export is on the way

    Args:
        core (object): The core application object
        token (str): Discord app token
        discord_recipient (str): Discord user ID of the recipient
        channel (str): Discord channel ID
        product (str): Name of the product being rendered
        discord_sender (str): Discord user ID of the sender
    """
    seq = os.getenv("PRISM_SEQUENCE", default="")
    shot = os.getenv("PRISM_SHOT", default="")
    asset = os.getenv("PRISM_ASSET", default="")

    if os.getenv("PRISM_ASSET") == "" or os.getenv("PRISM_ASSET") is None:
        message = API(core).get_render_message(
            discord_recipient, seq=seq, shot=shot, product=product, sender=discord_sender
        )
    else:
        message = API(core).get_render_message(
            discord_recipient, asset=asset, product=product, sender=discord_sender
        )

    channel_id = API(core).get_notify_custom_channel_id()

    if API(core).get_notify_user_method() == "Direct":
        post_send_direct_message(token=token, discord_recipient=discord_recipient, message=message)
    else:
        post_send_channel_message(
            token=token, channel_id=channel_id, discord_recipient=discord_recipient, message=message
        )
