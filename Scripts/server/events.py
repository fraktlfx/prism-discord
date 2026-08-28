import discord
import time
import json
import re

from prism_discord.client.prism.api import API

STATUS_COLORS = {
    "approved": 0x57F287,
    "needs_revised": 0xED4245,
    "cbb": 0x000000,
}


def _apply_to_versioninfo(core, versioninfo_path, status, note):
    with open(versioninfo_path, "r") as f:
        version_data = json.load(f)

    if API(core).get_approvals_update_status():
        if status is None:
            pass
        elif "status" in version_data:
            version_data["status"] = status
        else:
            version_data["status"] = status

    if "notes" in version_data:
        version_data["notes"].append(note)
    else:
        version_data["notes"] = [note]

    with open(versioninfo_path, "w") as f:
        json.dump(version_data, f, indent=4)


class RevisionNotesModal(discord.ui.Modal, title="Revision Notes"):
    notes = discord.ui.TextInput(
        label="Notes for the artist",
        style=discord.TextStyle.paragraph,
        placeholder="Describe the requested revisions...",
        max_length=4000,
    )

    def __init__(self, events, message, status, core):
        super().__init__(title="CBB Notes" if status == "cbb" else "Revision Notes")
        self.events = events
        self.message = message
        self.status = status
        self.core = core

    async def on_submit(self, interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        await self.events.update_status(
            self.message,
            self.status,
            interaction.user,
            str(self.notes),
        )
        versioninfo_path = self.events._get_versioninfo_path(self.message)
        prism_status = "cbb" if self.status == "cbb" else "att"
        note = self.events._versioninfo_note(
            interaction,
            self.message,
            str(self.notes),
        )
        _apply_to_versioninfo(self.core, versioninfo_path, prism_status, note)

        await interaction.followup.send("Revision notes sent to the artist.", ephemeral=True)


class DiscordEvents:
    def __init__(self, app, token, core):
        self.app = app
        self.token = token
        self.core = core
        self.button_handlers = {
            "approved": self.handle_approved,
            "needs_revised": self.handle_needs_revised,
            "cbb": self.handle_cbb,
        }

        # ------------------------------
        # REMEMBER, YOU CAN USE PCORE IN HERE TO ACCESS THE CORE FUNCTIONALITY TO FURTHER ENHANCE YOUR DISCORD APP
        # ------------------------------

    @staticmethod
    def _component_data(component):
        data = {"type": str(getattr(component, "type", "unknown"))}

        for attribute in ("id", "label", "custom_id", "content", "url", "accent_color"):
            value = getattr(component, attribute, None)
            if value is not None:
                data[attribute] = str(value)

        media = getattr(component, "media", None)
        if media is not None:
            data["media"] = str(media)

        children = getattr(component, "children", ())
        if children:
            data["components"] = [DiscordEvents._component_data(child) for child in children]

        return data

    async def handle_interaction(self, interaction):
        if interaction.type is not discord.InteractionType.component:
            return

        approvals_api = API(self.core)
        if approvals_api.get_approvals_role_status() and approvals_api.get_approvals_role() == "":
            await interaction.response.send_message(
                "The approvals role is enabled but it is missing an approval role.", ephemeral=True
            )
            return

        if approvals_api.get_approvals_role_status() and not self._has_approvals_role(
            interaction.user, approvals_api.get_approvals_role()
        ):
            await interaction.response.send_message(
                "You do not have permission to mark reviewables.", ephemeral=True
            )
            return

        custom_id = interaction.data.get("custom_id")
        print(f"Button interaction received: {custom_id} from {interaction.user}")
        message = interaction.message
        if message is not None:
            print(
                f"Source message: id={message.id}, channel={message.channel.id}, "
                f"content={message.content!r}, attachments={[attachment.url for attachment in message.attachments]}"
            )
            component_data = [self._component_data(component) for component in message.components]
            print(f"Source components: {json.dumps(component_data, indent=2)}")
        else:
            print("Button interaction did not include a source message.")

        handler = self.button_handlers.get(custom_id)

        if handler is None:
            print(f"No handler registered for button: {custom_id}")
            return

        await handler(interaction)

    @staticmethod
    def _has_approvals_role(member, approvals_role):
        if not approvals_role:
            return False

        return any(role.name.casefold() == approvals_role.casefold() for role in member.roles)

    async def handle_approved(self, interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        await self.update_status(interaction.message, "approved", interaction.user)
        versioninfo_path = self._get_versioninfo_path(interaction.message)
        note = self._versioninfo_note(
            interaction,
            interaction.message,
            "Marked as: Approved",
        )
        _apply_to_versioninfo(self.core, versioninfo_path, "apr", note)
        await interaction.followup.send("Marked as approved.", ephemeral=True)

    async def handle_needs_revised(self, interaction):
        await interaction.response.send_modal(
            RevisionNotesModal(self, interaction.message, "needs_revised", self.core)
        )

    async def handle_cbb(self, interaction):
        await interaction.response.send_modal(
            RevisionNotesModal(self, interaction.message, "cbb", self.core)
        )

    @staticmethod
    def _artist_id(message):
        for component in message.components:
            for child in getattr(component, "children", ()):
                if getattr(child, "id", None) != 2:
                    continue

                match = re.search(r"discord\.com/users/(\d+)", child.content)
                if match:
                    return int(match.group(1))

        return None

    @staticmethod
    def _get_versioninfo_path(message):
        for component in message.components:
            for child in getattr(component, "children", ()):
                if getattr(child, "id", None) != 6:
                    continue

                return child.content

        return None

    @staticmethod
    def _versioninfo_note(interaction, source_message, content):
        author = getattr(interaction.user, "display_name", interaction.user.name)
        return {
            "date": time.time(),
            "author": author,
            "content": content,
            "replies": [],
            "id": str(source_message.id),
        }

    @staticmethod
    async def _set_accent_color(message, status):
        view = discord.ui.LayoutView.from_message(message, timeout=None)
        for component in view.children:
            if isinstance(component, discord.ui.Container):
                component.accent_color = STATUS_COLORS[status]
                break
        else:
            raise ValueError("The review message does not contain a container component.")

        return await message.edit(view=view)

    @staticmethod
    async def _get_thread(message, status):
        if message.thread is not None:
            return message.thread

        try:
            return await message.fetch_thread()
        except discord.NotFound:
            return await message.create_thread(name=f"Review {status.replace('_', ' ')}")

    async def update_status(self, message, status, reviewer, notes=None):
        message = await self._set_accent_color(message, status)
        artist_id = self._artist_id(message)
        thread = await self._get_thread(message, status)

        if artist_id is None:
            raise ValueError(
                "The review message does not contain an artist component with a Discord user ID."
            )

        status_text = status.replace("_", " ").title()
        content = f"<@{artist_id}> \nMarked as {status_text} by {reviewer.mention}."
        if notes:
            content = f"{content}\n\n**Revision notes**\n{notes}"

        return await thread.send(content, allowed_mentions=discord.AllowedMentions(users=True))
