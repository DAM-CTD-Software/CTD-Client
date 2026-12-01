import sys
from importlib.resources import as_file, files
from pathlib import Path

from platformdirs import user_config_dir
from PySide6.QtWidgets import QApplication

from ctdclient import __version__
from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.controller_qt.configcontroller import ConfigurationController
from ctdclient.utils import get_config_path
from ctdclient.view_qt.mainWindow import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CTD-Client")
    app.setApplicationVersion(__version__)

    config_dir = Path(user_config_dir("ctdclient"))
    templates = files("ctdclient.resources").joinpath("templates")
    with as_file(templates) as template_dir:
        config_path = get_config_path(config_dir, template_dir)

    config = ConfigurationFile(config_path)
    window = MainWindow()
    ConfigurationController(config, window)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
