from typing import Any

import logging
from prism_discord.client.prism.utils.logging import DISCORD_LOGGING_NAMESPACE

from prism_discord.client.prism.api import API
from prism_discord.client.discord.api.get import get_guild_members

# -----------
# Initialize logger and log the callback trigger.
# -----------
logger = logging.getLogger(f"{DISCORD_LOGGING_NAMESPACE}.{__name__}")


def onWriteGizmoCreated(core: Any, origin: Any, node: Any):
    """
    Callback function triggered when a Write Gizmo is created.
    It sets up the Discord notification options in the State Manager UI.

    Args:
        core (Any): The core application object.
        origin (Any): The origin of the callback.
        node (Any): The node that triggered the callback.
    """

    try:
        import nuke
    except Exception as e:
        logger.error(f"Failed to import nuke module: {e}")
        return

    if "discord_div" in node.knobs():
        return

    try:
        discord_label_knob = nuke.Text_Knob("discord_div", "")
        discord_header = nuke.Text_Knob("discord_header", "", "<b>Discord</b>")
        discord_label_knob.setFlag(nuke.STARTLINE)
        node.addKnob(discord_label_knob)
        node.addKnob(discord_header)

        publish_knob = nuke.Boolean_Knob("discord_publish", "Publish to Discord")
        publish_knob.setFlag(nuke.STARTLINE)
        node.addKnob(publish_knob)

        notify_knob = nuke.Boolean_Knob("discord_notify", "Notify Artist")
        notify_knob.setFlag(nuke.STARTLINE)
        node.addKnob(notify_knob)

        spacing = nuke.Text_Knob("pad", "", "    ")
        spacing.clearFlag(nuke.STARTLINE)
        node.addKnob(spacing)

        notify_artists_knob = nuke.Enumeration_Knob("discord_notify_artists", "", [])
        notify_artists_knob.clearFlag(nuke.STARTLINE)
        node.addKnob(notify_artists_knob)
        _populate_notify_artists(core, node)

        if API(core).get_server_approvals():
            approvals_knob = nuke.Enumeration_Knob(
                "discord_approvals", "Status", ["Work in Progress", "Request Review"]
            )
            approvals_knob.setFlag(nuke.STARTLINE)
            node.addKnob(approvals_knob)

        comments_knob = nuke.Multiline_Eval_String_Knob("discord_comments", "Comments (optional)")
        node.addKnob(comments_knob)
    except Exception as e:
        logger.error(f"Failed to set up Discord knobs on the Prism Write Gizmo: {e}")


def _populate_notify_artists(core: Any, node: Any):
    """
    Populate the notify artists dropdown in the Write Gizmo Discord tab.

    Args:
        core (Any): The core application object.
        node (Any): The Write Gizmo node.
    """

    try:
        token = API(core).get_app_token()
        guild_members = get_guild_members(token=token, guild_id=API(core).get_current_guild_id())
        print(f"Retrieved guild members: {guild_members}")

        users = []
        for member in guild_members:
            users.append(member["name"])

        notify_artists_knob = node.knob("discord_notify_artists")
        if notify_artists_knob:
            notify_artists_knob.setValues(users)
        else:
            logger.error("Notify artists knob not found on the node.")

    except Exception as e:
        logger.error(f"Failed to populate notify artists: {e}")
