from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.controller.configcontroller import ConfigurationController
from ctdclient.controller.processingcontroller import ProcessingController
from ctdclient.view_qt.mainWindow import MainWindow


class MainController:
    """Create the Qt window and wire its feature controllers."""

    def __init__(self, config: ConfigurationFile) -> None:
        self.mainwindow = MainWindow()
        self.config_controller = ConfigurationController(
            config, self.mainwindow
        )
        self.processing_controller = ProcessingController(
            config, self.mainwindow.processing_window
        )
