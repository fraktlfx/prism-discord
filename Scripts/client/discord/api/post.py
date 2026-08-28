import os
import json
import requests

from prism_discord.server.components import DiscordComponents


API_VERSION = "v10"


def post_message(token: str, channel_id: str, content: str, discord_user: dict, state_data: dict):
    """
    Post a message to a Discord channel with an attached file.

    Args:
        token (str): The Discord bot token.
        channel_id (str): The ID of the Discord channel to post the message to.
        content (str): The file path of the content to be uploaded.
        discord_user (dict): The Discord user information of the user posting the message.
        state_data (dict): Additional state data.
    """
    url = f"https://discord.com/api/{API_VERSION}/channels/{channel_id}/messages"
    headers = {"Authorization": f"Bot {token}"}
    filename = os.path.basename(content)

    accent_color = int("703487", 16)

    container_components = [
        DiscordComponents.file_component(content),
    ]

    container_components.append(DiscordComponents.author_section(discord_user))

    if state_data.get("comments"):
        container_components.append(DiscordComponents.comment_field(state_data["comments"]))

    if state_data.get("status") == "Request Review":
        container_components.append(DiscordComponents.separator_component())
        container_components.append(DiscordComponents.status_component_buttons())
        accent_color = int("F08000", 16)

    container_components.append(DiscordComponents.separator_component())
    container_components.append(
        DiscordComponents.footer_component(state_data.get("versioninfo", ""))
    )
    payload = {
        "flags": 1 << 15,
        "attachments": [
            {
                "id": 0,
                "filename": filename,
            }
        ],
        "components": [
            {
                "type": 17,
                "accent_color": accent_color,
                "components": container_components,
            }
        ],
    }

    with open(content, "rb") as file_stream:
        # Discord expects file parts to be named files[<attachment_id>].
        files = {"files[0]": (filename, file_stream)}
        response = requests.post(
            url,
            headers=headers,
            files=files,
            data={"payload_json": json.dumps(payload)},
        )

    if response.json().get("code") == 40005:
        return 40005

    if response.status_code in (200, 201):
        return response.json()
    else:
        return None


def post_send_channel_message(token: str, channel_id: str, discord_recipient: str, message: str):
    """
    Send a message to a Discord channel.

    Args:
        token (str): The Discord bot token.
        channel_id (str): The ID of the Discord channel.
        discord_recipient (str): The Discord user ID of the recipient (for mention purposes).
        message (str): The message content to be sent.
    """
    url = f"https://discord.com/api/{API_VERSION}/channels/{channel_id}/messages"
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    payload = {"content": f"<@{discord_recipient}>\n{message}"}

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code in (200, 201):
        return response.json()
    else:
        return None


def post_send_direct_message(token: str, discord_recipient: str, message):
    """
    Send a direct message to a Discord user.

    Args:
        token (str): The Discord bot token.
        discord_recipient (str): The Discord user ID of the recipient.
        message (str): The message content to be sent.
    """
    url = f"https://discord.com/api/{API_VERSION}/users/@me/channels"
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    payload = {"recipient_id": discord_recipient}

    # Create a DM channel with the recipient
    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        dm_channel_id = response.json()["id"]
        # Send the message to the DM channel
        message_url = f"https://discord.com/api/{API_VERSION}/channels/{dm_channel_id}/messages"
        message_payload = {"content": message}
        message_response = requests.post(message_url, headers=headers, json=message_payload)

        if message_response.status_code in (200, 201):
            return message_response.json()
        else:
            return None
    else:
        return None


def post_signout_discord(token: str, client_id: str, client_secret: str):
    url = f"https://discord.com/api/{API_VERSION}/oauth2/token/revoke"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "token": token,
        "client_id": client_id,
        "client_secret": client_secret,
    }

    response = requests.post(url, headers=headers, data=data)

    if response.status_code == 200:
        print("Successfully signed out from Discord.")
    else:
        print("Failed to sign out from Discord.")
