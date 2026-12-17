import sys
from importlib.resources import files
from pathlib import Path

from platformdirs import user_config_dir

from ctdclient.__init__ import __version__
from ctdclient.configurationhandler import ConfigurationFile, InvalidConfigFile
from ctdclient.eventmanager import EventManager
from ctdclient.utils import (
    create_new_config_file,
    get_config_path,
)

if getattr(sys, "frozen", False):
    ROOT_PATH = Path(sys.executable).parent
    RESOURCES_PATH = Path(sys._MEIPASS)
else:
    RESOURCES_PATH = files("ctdclient.resources")
VERSION = __version__
STYLESHEET_PATH = RESOURCES_PATH.joinpath("style.qss")
ICON_PATH = RESOURCES_PATH.joinpath("icon.ico")
TEMPLATE_PATH = RESOURCES_PATH.joinpath("templates")
PROCESSING_TEMPLATE_PATH = TEMPLATE_PATH.joinpath("processing_template.toml")
CONFIG_PATH = Path(user_config_dir("ctdclient"))
CONFIG_FILE_PATH = get_config_path(CONFIG_PATH, TEMPLATE_PATH)
try:
    config = ConfigurationFile(CONFIG_FILE_PATH)
    WRONG_CONFIG = False
except InvalidConfigFile:
    create_new_config_file(
        CONFIG_FILE_PATH, TEMPLATE_PATH.joinpath("ctdclient.toml")
    )
    config = ConfigurationFile(CONFIG_FILE_PATH)
    WRONG_CONFIG = True

cruise_name = "unknown"
cruise_head = "unknown"

global last_ctd_station
last_ctd_station = ""

event_manager = EventManager()
