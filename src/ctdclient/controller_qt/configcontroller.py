from PySide6.QtCore import QObject
from PySide6.QtWidgets import QCheckBox

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.view_qt.mainWindow import MainWindow


class ConfigurationController(QObject):
    def __init__(self, config: ConfigurationFile, window: MainWindow):
        super().__init__(window)
        self.config = config

        # -------------------- Saved Measurement settings --------------------
        self._bind_checkbox(
            window.measurements_window.autoproccess,
            "processing",
            "auto_process",
        )

    def _bind_checkbox(
        self, checkbox: QCheckBox, section: str, key: str
    ) -> None:
        checkbox.setChecked(self.config[section].get(key, False))
        checkbox.toggled.connect(
            lambda checked: self._save_setting(section, key, checked)
        )

    def _save_setting(self, section: str, key: str, value: bool) -> None:
        self.config[section][key] = value
        self.config.write(use_internal_values=False)
