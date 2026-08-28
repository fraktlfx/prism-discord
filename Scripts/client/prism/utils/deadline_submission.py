import os


def deadline_submission_script(core: object, output: str, state_data: dict) -> str:
    """
    Generate a Deadline submission script for Discord upload.
    Args:
        core (object): The core application object.
        output (str): The output file path.
        state_data (dict): The state data containing settings from the state manager

    Return:
        str: Submission used to submit content from Deadline to Discord.
    """

    root = os.path.join(core.prismRoot, "Scripts")
    root = root.replace("\\", "/")
    project = state_data["project"]
    code = f"""
import os
import sys
sys.path.append("{root}")
import PrismCore

pcore = PrismCore.create(prismArgs=["noUI", "{project}"])

discord = pcore.getPlugin('Discord')

discord.publish_to_discord(r"{output}", {state_data})
"""

    return code
