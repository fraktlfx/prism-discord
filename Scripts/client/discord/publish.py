import os
import json

from prism_discord.client.prism.api import API
from prism_discord.client.prism.ui import SuccessfulPOST, UploadDialog
from prism_discord.client.prism.utils.convert_image_sequence import check_conversion, log_and_print

from prism_discord.client.discord.discord_config import DiscordConfig
from prism_discord.client.discord.api.get import get_channel_id
from prism_discord.client.discord.api.post import post_message

from qtpy.QtCore import QTimer


class Publish:
    def __init__(self, core: object):
        self.core = core

    def publish_to_discord(self, file: str, state_data: dict):
        """
        Publish the given file to Discord based on the provided state data.

        Args:
            file (str): The file path to be published.
            state_data (dict): The state data containing settings from the state manager.
        """
        log_and_print(10, f"Preparing to publish to Discord: {file}")

        # -----------
        # Determine if the file is being published from the Media Browser or the Execution Graph and check if conversion is needed based on the file extension and user settings.
        # If the file is being published from the Media Browser, skip the conversion check and publish the file directly, as the Media Browser publish should already handle conversion settings.
        # -----------
        if state_data["ui"] != "Media" and state_data["ui"] != "EG":
            log_and_print(
                10,
                f"Publishing file from non-Media Browser/Execution Graph UI: {file}",
            )

            ext = os.path.splitext(file)[1].replace(".", "")
            upload = check_conversion(
                core=self.core, state_data=state_data, ext=ext, output_path=file
            )[0]
            log_and_print(
                10,
                f"File after conversion check: {upload}",
            )

        else:
            upload = file
            log_and_print(
                10,
                f"Publishing file from Media Browser: {upload}",
            )

        # -----------
        # Retrieve the Discord app token from the Prism API and log it for debugging purposes.
        # -----------
        try:
            token = API(self.core).get_app_token()

        except Exception as e:
            raise Exception(
                f"Failed to retrieve Discord app token. Please check your settings.\n\n{e}"
            )

        try:
            upload.replace("\\", "/")
        except Exception as e:
            print("")

        # -----------
        # If you are not publishing from a Deadline job, use a single shot timer to delay the upload to ensure that the publish process has completed
        # and the file is fully written before attempting to upload to Discord.
        # -----------
        if state_data["ui"] != "DL" and state_data["ui"] != "EG":
            log_and_print(10, "Publishing from non-Deadline UI, using QTimer to delay upload.")
            QTimer.singleShot(
                0,
                lambda: self.upload_to_discord(
                    token=token,
                    file=upload,
                    state_data=state_data,
                ),
            )

        else:
            log_and_print(10, "Publishing from a Deadline job.")
            self.upload_to_discord(
                token=token,
                file=upload,
                state_data=state_data,
            )

    def upload_to_discord(self, token, file, state_data):
        """
        Upload the file to Discord and update the message with metadata.
        Args:
            token (str): The Discord app token.
            file (str): The file path to be uploaded.
            state_data (dict): The state data containing settings from the state manager/media browser.
        """
        # -----------
        # If the file is being published from the Media Browser, prompt the upload dialog.
        # -----------
        if state_data["ui"] == "Media":
            upload_dialog = UploadDialog()
            upload_dialog.show()

        # -----------
        # Get the current project name, Discord channel ID, and Discord User
        # -----------
        current_project = f"{state_data['project']}"
        guild_id = API(self.core).get_current_guild_id()
        channel_id = get_channel_id(token, guild_id, current_project)

        if state_data["ui"] == "DL":
            discord_user = {
                "username": state_data.get("username"),
                "user_id": state_data.get("user_id"),
                "user_avatar": state_data.get("user_avatar"),
            }
        else:
            discord_user = {
                "username": API(self.core).get_prism_discord_username(),
                "user_id": API(self.core).get_prism_discord_user_id(),
                "user_avatar": API(self.core).get_prism_discord_user_avatar(),
            }

        try:
            state_data["versioninfo"] = state_data.get("versioninfo", "").as_posix()
        except AttributeError:
            pass

        upload_result = None
        try:
            upload_result = post_message(
                token=token,
                channel_id=channel_id,
                content=file,
                discord_user=discord_user,
                state_data=state_data,
            )
        except Exception as e:
            log_and_print(40, f"Failed to upload file to Discord: {e}")

        if upload_result == 40005:
            if state_data["ui"] == "Media":
                self.core.popup(
                    "Your file was too large to upload to Discord either due to individual or server upload limits.\n\nPlease check the file size and try again."
                )
            log_and_print(40, "File upload to Discord failed due to file size limit.")
            return

        if not upload_result:
            if state_data["ui"] == "Media":
                SuccessfulPOST(False, state_data["ui"])
            log_and_print(40, "File upload to Discord failed, no response received.")
            return

        self._check_statuses_in_project_config()

        self._change_status_in_versioninfo(
            versioninfo=state_data["versioninfo"], state_data=state_data
        )

        self._apply_info_to_versioninfo(
            versioninfo=state_data["versioninfo"], id=upload_result.get("id")
        )

        if state_data["ui"] == "Media":
            upload_dialog.close()
            SuccessfulPOST(True, state_data["ui"])
            log_and_print(10, "File uploaded to Discord successfully.")

    def _apply_info_to_versioninfo(self, versioninfo: str, id: str):
        """
        Apply the Discord message id to the versioninfo.json file.

        Args:
            versioninfo (str): The path to the versioninfo.json file.
            id (str): The Discord message id to be added.
        """
        try:
            with open(versioninfo, "r", encoding="utf-8") as f:
                data = json.load(f)

            data["discord"] = {"id": id}

            with open(versioninfo, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)

            log_and_print(10, f"Updated versioninfo.json with Discord id: {id}")

        except Exception as e:
            log_and_print(40, f"Failed to update versioninfo.json: {e}")

    def _change_status_in_versioninfo(self, versioninfo: str, state_data: dict):
        # If the Project Management plugin is enabled and the project manager is Prism, update the version status based on the Discord's status
        with open(versioninfo, "r") as f:
            versioninfo = json.load(f)

        if (
            self.core.getPlugin("ProjectManagement")
            and API(self.core).get_project_manager() == "Prism"
            and API(self.core).get_approvals_update_status()
        ):
            if state_data.get("status") == "Request Review":
                versioninfo["status"] = "rev"
            else:
                versioninfo["status"] = "ip"
        else:
            log_and_print(
                10,
                "Project Management plugin is not enabled or project manager is not Prism, skipping status update in versioninfo.",
            )

        with open(state_data["versioninfo"], "w") as f:
            json.dump(versioninfo, f, indent=4)
            log_and_print(10, "Successfully applied Discord information to versioninfo file.")

    def _check_statuses_in_project_config(self):
        cbb_status = {
            "name": "Could Be Better",
            "abbreviation": "cbb",
            "icon": "",
            "color": [85, 85, 127],
            "tasks": False,
            "products": True,
            "media": True,
        }
        att_status = {
            "name": "Needs Revised",
            "abbreviation": "att",
            "icon": "",
            "color": [170, 0, 0],
            "tasks": False,
            "products": True,
            "media": True,
        }
        if (
            self.core.getPlugin("ProjectManagement")
            and API(self.core).get_project_manager() == "Prism"
        ):
            status_list = API(self.core).get_media_status_list()
            status_abb_list = []
            for sl in status_list:
                status_abb_list.append(sl.get("abbreviation"))

            if "cbb" not in status_abb_list or "att" not in status_abb_list:
                project_config = DiscordConfig(self.core).load_config(mode="project")
                prism_statuses = project_config["prjManagement"].get("prism_status", [])

                if "cbb" not in status_abb_list:
                    prism_statuses.append(cbb_status)
                    log_and_print(10, "Added 'Could Be Better' status to prism_statuses")

                if "att" not in status_abb_list:
                    prism_statuses.append(att_status)
                    log_and_print(10, "Added 'Needs Revised' status to prism_statuses")

                project_config["prjManagement"]["prism_status"] = prism_statuses
                DiscordConfig(self.core).save_config_setting(project_config, mode="project")
        else:
            log_and_print(
                10,
                "Project Management plugin is not enabled or project manager is not Prism, skipping status check and update in project config.",
            )
            return
