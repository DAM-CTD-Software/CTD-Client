from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.controller.bottlecontroller import BottleController
from ctdclient.controller.configcontroller import ConfigurationController
from ctdclient.controller.metadatacontroller import MetadataController
from ctdclient.controller.processingcontroller import ProcessingController
from ctdclient.controller.profilecontroller import ProfileController
from ctdclient.view.mainWindow import MainWindow


class MainController:
    """Create the Qt window and wire its feature controllers."""

    def __init__(self, config: ConfigurationFile) -> None:
        self.mainwindow = MainWindow()
        self.profile_controller = ProfileController(
            config, self.mainwindow.settings_window.profile_settings
        )
        self.config_controller = ConfigurationController(
            config, self.mainwindow
        )
        self.metadata_controller = MetadataController(config, self.mainwindow)
        self.processing_controller = ProcessingController(
            config, self.mainwindow.processing_window
        )
        self.bottle_controller = BottleController(
            self.mainwindow.measurements_window.bottle_depths,
            self.mainwindow.settings_window.measurement_settings.bottles_edit,
        )
