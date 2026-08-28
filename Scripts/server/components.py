import os


class DiscordComponents:
    """
    Class to create Discord components for Prism.
    """

    def __init__(self):
        pass

    @staticmethod
    def file_component(file_path: str) -> dict:
        """
        Create a dictionary for the file component of the Discord embed.

        Args:
            file_path (str): The path to the file to be uploaded.
        Returns:
            dict: A dictionary containing the file component.
        """
        return {
            "type": 12,
            "id": 1,
            "items": [
                {
                    "media": {
                        "url": f"attachment://{os.path.basename(file_path)}",
                    }
                }
            ],
        }

    @staticmethod
    def author_section(discord_user: dict) -> dict:
        """
        Create a dictionary for the author section of the Discord embed.

        Args:
            discord_user (dict): A dictionary containing Discord user information.
        Returns:
            dict: A dictionary containing the author section.
        """
        return {
            "type": 10,
            "id": 2,
            "content": f"**Artist**\n[{discord_user['username']}](https://discord.com/users/{discord_user['user_id']})",
        }

    @staticmethod
    def seq_shot_component(seq: str, shot: str) -> dict:
        """
        Create a dictionary for the sequence and shot component of the Discord embed.

        Args:
            seq (str): The sequence name.
            shot (str): The shot name.
        Returns:
            dict: A dictionary containing the sequence and shot component.
        """
        return {
            "type": 10,
            "id": 3,
            "content": f"**Sequence | Shot**:\n{seq} | {shot}",
        }

    @staticmethod
    def comment_field(comments: str) -> dict:
        """
        Create a dictionary for the comment field in the Discord embed.

        Returns:
            dict: A dictionary containing the comment field.
        """
        return {"type": 10, "id": 4, "content": f"**Comments**\n{comments}"}

    @staticmethod
    def status_component_buttons() -> dict:
        """
        Create a dictionary of status component buttons for Discord.

        Returns:
            dict: A dictionary containing the status component buttons.
        """
        return {
            "type": 1,
            "id": 5,
            "components": [
                {
                    "type": 2,
                    "label": "Approved",
                    "style": 3,
                    "custom_id": "approved",
                },
                {
                    "type": 2,
                    "label": "Needs Revised",
                    "style": 4,
                    "custom_id": "needs_revised",
                },
                {
                    "type": 2,
                    "label": "CBB",
                    "style": 2,
                    "custom_id": "cbb",
                },
            ],
        }

    @staticmethod
    def footer_component(text: str) -> dict:
        """
        Create a dictionary for the footer component in the Discord embed.

        Args:
            text (str): The text to be displayed in the footer.
        Returns:
            dict: A dictionary containing the footer component.
        """
        return {"type": 10, "id": 6, "content": text}

    @staticmethod
    def separator_component() -> dict:
        """
        Create a dictionary for a separator component in the Discord embed.

        Returns:
            dict: A dictionary containing the separator component.
        """
        return {"type": 14, "divider": True, "spacing": 1}
