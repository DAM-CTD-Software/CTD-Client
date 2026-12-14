from PySide6.QtCore import QObject
from PySide6.QtWidgets import QCheckBox, QLineEdit

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.view_qt.mainWindow import MainWindow


class ConfigurationController(QObject):
    def __init__(self, config: ConfigurationFile, window: MainWindow) -> None:
        super().__init__(window)
        self.config = config

        self._bind_checkbox(
            window.measurements_window.autoproccess,
            "measurement",
            "auto_process",
        )

        self._bind_line_edit(
            window.settings_window.measurement_settings.seasave_psa_edit,
            "settings.measurement",
            "seasave_psa",
        )

    def _bind_checkbox(
        self, checkbox: QCheckBox, section: str, key: str
    ) -> None:
        checkbox.setChecked(self.config.get_section(section)[key])
        checkbox.toggled.connect(
            lambda checked: self.config.save_setting(section, key, checked)
        )

    def _bind_line_edit(
        self, line_edit: QLineEdit, section: str, key: str
    ) -> None:
        line_edit.setText(self.config.get_section(section)[key])
        line_edit.textChanged.connect(
            lambda text: self.config.save_setting(section, key, text)
        )
