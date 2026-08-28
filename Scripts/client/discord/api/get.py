import requests
from pprint import pprint
from prism_discord.client.prism.utils import log_and_print

API_VERSION = "v10"


def get_current_guild_id(token: str, guild_name: str) -> str:
    url = f"https://discord.com/api/{API_VERSION}/users/@me/guilds"
    print("App Token:", token)
    headers = {"Authorization": f"Bot {token}"}

    response = requests.get(url, headers=headers)
    data = response.json()

    for d in data:
        pprint(d)
        if d["name"].lower() == guild_name.lower():
            return d["id"]

    log_and_print(40, f"Guild '{guild_name}' not found for the provided token.")
    return ""


def get_channel_id(token: str, guild_id: str, current_project: str) -> str:
    url = f"https://discord.com/api/{API_VERSION}/guilds/{guild_id}/channels"
    headers = {"Authorization": f"Bot {token}"}
    response = requests.get(url, headers=headers)
    data = response.json()

    for d in data:
        if d.get("name") == "Text Channels":
            t_id = d["id"]

        if d.get("name") == current_project and d.get("parent_id") == t_id:
            channel_id = d["id"]

    return channel_id


def get_guild_members(token: str, guild_id: str) -> list:
    url = f"https://discord.com/api/{API_VERSION}/guilds/{guild_id}/members"
    headers = {"Authorization": f"Bot {token}"}
    params = {"limit": 1000}
    response = requests.get(url, headers=headers, params=params)

    data = response.json()

    members = []
    for m in data:
        if "bot" in m["user"] and m["user"]["bot"]:
            continue

        if m.get("nick") is None:
            nickname = m["user"]["global_name"]
        else:
            nickname = m.get("nick", m["user"]["global_name"])

        user_id = m["user"]["id"]

        members.append({"id": user_id, "name": nickname})

    return members


def get_guild_roles(token: str, guild_id: str) -> list:
    url = f"https://discord.com/api/{API_VERSION}/guilds/{guild_id}/roles"
    headers = {"Authorization": f"Bot {token}"}
    response = requests.get(url, headers=headers)

    data = response.json()

    roles = []
    for r in data:
        roles.append({"id": r["id"], "name": r["name"]})

    return roles
