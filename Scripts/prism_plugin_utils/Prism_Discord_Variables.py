import os
from typing import Any

class Prism_Discord_Variables(object):
    def __init__(self, core: Any, plugin: Any):
        self.version = "v2.1.1"
        self.pluginName = "Discord"
        self.pluginType = "Custom"
        self.platforms = ["Windows"]
        self.pluginDirectory = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
