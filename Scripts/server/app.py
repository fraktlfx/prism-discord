import os
import sys


def setupPaths():
    sys.path.append(os.getenv("DISCORDPATH", default=""))
    sys.path.append(os.getenv("SCRIPTSPATH", default=""))
    sys.path.append(os.getenv("PRISMPATH", default=""))
    sys.path.append(os.getenv("PRISM_CORE", default=""))
    sys.path.append(os.getenv("PRISM_UTILS", default=""))
    sys.path.extend(os.getenv("PATH", default="").split(";"))


setupPaths()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import discord
import asyncio
import PrismCore
from events import DiscordEvents


class DiscordApp(discord.Client):
    def __init__(self, token: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.token = token
        self.pcore = PrismCore.create(prismArgs=["noUI"])
        self.events = DiscordEvents(self, self.token, self.pcore)

    async def on_ready(self):
        print(f"Logged in as {self.user} (ID: {self.user.id})")
        print("------")

    async def on_message(self, message):
        # Ignore messages sent by the bot itself
        if message.author.id == self.user.id:
            return

        print(f"Message from {message.author}: {message.content}")

    async def on_interaction(self, interaction):
        await self.events.handle_interaction(interaction)


if __name__ == "__main__":
    intents = discord.Intents.default()
    intents.message_content = True

    client = DiscordApp(sys.argv[1], intents=intents)
    asyncio.run(client.start(client.token))
