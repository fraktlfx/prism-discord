import os
import sys
import types

scripts = os.path.dirname(__file__)
root = os.path.dirname(scripts)
modules = os.path.join(root, "PythonLibs")

for path in (modules, root):
    if path not in sys.path:
        sys.path.insert(0, path)

namespace = sys.modules.get("prism_discord")
if namespace is None:
    namespace = types.ModuleType("prism_discord")
    namespace.__path__ = [scripts]
    sys.modules["prism_discord"] = namespace

from prism_discord.client.prism.utils.logging import setup_logging
import prism_discord.client.discord.api as discord_api
from prism_discord.client.prism.api import API
from prism_discord.client.discord.publish import Publish
from prism_discord.prism_plugin_utils.Prism_Discord_externalAccess_Functions import (
    Prism_Discord_externalAccess_Functions,
)
from prism_discord.prism_plugin_utils.Prism_Discord_Functions import Prism_Discord_Functions
from prism_discord.prism_plugin_utils.Prism_Discord_Variables import Prism_Discord_Variables


class Prism_Discord(
    Prism_Discord_Variables,
    Prism_Discord_Functions,
    Prism_Discord_externalAccess_Functions,
    Publish,
    API,
):
    def __init__(self, core):
        self.core = core

        setup_logging(log_dir=os.path.dirname(self.core.configs.getConfigPath("user")), level=20)
        Prism_Discord_Variables.__init__(self, core, self)

        Prism_Discord_Functions.__init__(self, core, self)
        Prism_Discord_externalAccess_Functions.__init__(self, core, self)
        Publish.__init__(self, core)
        API.__init__(self, core)

        for func in discord_api.__all__:
            if not hasattr(self, func):
                setattr(self, func, getattr(discord_api, func))
