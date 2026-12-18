import tomlkit
from PySide6.QtCore import QObject
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QGroupBox,
    QLineEdit,
    QSpinBox,
)

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.view.mainWindow import MainWindow
from ctdclient.view.settings import Measurement, MetadataTable


class ConfigurationController(QObject):
    def __init__(self, config: ConfigurationFile, window: MainWindow) -> None:
        super().__init__(window)
        self.config = config

        # Measurement tab
        tab = window.measurements_window
        checkboxes = {
            "auto_start": tab.autostart,
            "auto_process": tab.autoproccess,
        }
        for key, checkbox in checkboxes.items():
            self._bind_checkbox(checkbox, "measurement", key)

        tab.last_filename.setText(
            config.get_setting("measurement.state", "last_filename") or "--"
        )

        # ----------------Settings tab---------------------------
        # -------------Measurement section-----------------------
        measurement = window.settings_window.measurement_settings
        section = "settings.measurement"
        self._bind_operators(measurement, tab.operator)

        line_edits = {
            "seasave_psa": measurement.seasave_psa_edit,
            "output_directory": measurement.output_dir_edit,
            "xmlcon": measurement.xmlcon_edit,
            "position_alias_override": measurement.pos_alias_override,
        }
        for key, widget in line_edits.items():
            self._bind_line_edit(widget, section, key)

        spinboxes = {
            "bottle_count": measurement.bottles_edit,
            "cast_number": measurement.cast_number,
        }
        for key, spinbox in spinboxes.items():
            self._bind_spinbox(spinbox, section, key)

        # ------------------Proccessing section----------------
        self._bind_line_edit(
            window.settings_window.proccessing_settings.proccessing_output_edit,
            "settings.processing",
            "file_type_dir",
        )

        # ------------------Expert settings--------------------
        expert = window.settings_window.expert_settings
        general = expert.general
        section = "settings.expert"
        self._bind_line_edit(general.seasave_exe_edit, section, "seasave_exe")
        self._bind_checkbox(
            general.downcast_only_option, section, "downcast_option"
        )
        self._bind_checkbox(general.debugging, section, "debugging")
        self._bind_spinbox(
            general.minimum_bottle_difference_edit,
            section,
            "minimum_bottle_difference",
        )
        self._bind_line_edit(
            expert.email.smtp_server_edit, section, "smtp_server"
        )
        self._bind_spinbox(expert.email.smtp_port_edit, section, "smtp_port")
        self._bind_line_edit(
            expert.email.smtp_email_edit, section, "smtp_email"
        )

        # ---------------Dship/Metadata injection----------------
        metadata = expert.meta_injection
        section = "settings.sources.DSHIP"
        dialog = metadata.sources_pop_up_dialog
        self._bind_line_edit(dialog.dship_base_url, section, "base_url")
        self._bind_spinbox(
            dialog.dship_fetch_interval, section, "fetch_interval_seconds"
        )

        section = "settings.expert"
        self._bind_metadata_table(
            metadata.table, section, "metadata_injection"
        )
        self._bind_checkbox(
            metadata.additional_group, section, "show_additional_parameters"
        )
        self._bind_metadata_table(
            metadata.additional_table, section, "additional_parameters"
        )

    def _bind_checkbox(
        self, checkbox: QCheckBox | QGroupBox, section: str, key: str
    ) -> None:
        checkbox.setChecked(self.config.get_setting(section, key))
        checkbox.toggled.connect(
            lambda checked: self.config.save_setting(section, key, checked)
        )

    def _bind_line_edit(
        self, line_edit: QLineEdit, section: str, key: str
    ) -> None:
        line_edit.setText(self.config.get_setting(section, key))
        line_edit.textChanged.connect(
            lambda text: self.config.save_setting(section, key, text)
        )

    def _bind_spinbox(
        self, spinbox: QSpinBox | QDoubleSpinBox, section: str, key: str
    ) -> None:
        spinbox.setValue(self.config.get_setting(section, key))
        spinbox.valueChanged.connect(
            lambda value: self.config.save_setting(section, key, value)
        )

    def _bind_operators(self, settings: Measurement, combo: QComboBox) -> None:
        operators = settings.operators
        operators.addItems(
            self.config.get_setting("settings.measurement", "operator_names")
        )
        combo.setModel(operators.model())
        selected = self.config.get_setting("measurement", "selected_operator")
        combo.setCurrentIndex(combo.findText(selected))
        combo.currentTextChanged.connect(
            lambda text: self.config.save_setting(
                "measurement", "selected_operator", text
            )
        )

        def save_names() -> None:
            names = [operators.itemText(i) for i in range(operators.count())]
            self.config.save_setting(
                "settings.measurement", "operator_names", names
            )

        def add_operator() -> None:
            name = settings.operator_edit.text().strip()
            if name and operators.findText(name) == -1:
                operators.addItem(name)
                settings.operator_edit.clear()
                save_names()

        def delete_operator() -> None:
            index = operators.currentIndex()
            if index < 0:
                return
            if index == combo.currentIndex():
                combo.setCurrentIndex(-1)
            operators.removeItem(index)
            save_names()

        settings.add_operator_btn.clicked.connect(add_operator)
        settings.delete_operator_btn.clicked.connect(delete_operator)

    def _bind_metadata_table(
        self, table: MetadataTable, section: str, key: str
    ) -> None:
        mappings = self.config.get_setting(section, key)
        for row, mapping in enumerate(mappings):
            if table.dynamic:
                table.add_row()

            table.item(row, 0).setText(mapping["key"])
            table.cellWidget(row, 1).setCurrentText(mapping["source"])
            editor = table.cellWidget(row, 2).currentWidget()
            value = mapping["value"]
            if mapping["source"] == "CTD-Client":
                editor.setCurrentIndex(editor.findData(value))
            else:
                editor.setText(value)

        def save_metadata() -> None:
            entries = tomlkit.array().multiline(True)
            for row in range(table.rowCount()):
                name = table.item(row, 0).text().strip()
                source = table.cellWidget(row, 1).currentText()
                editor = table.cellWidget(row, 2).currentWidget()
                if source == "CTD-Client":
                    value = editor.currentData()
                else:
                    value = editor.text().strip()
                if table.dynamic or name or value:
                    entries.append(
                        {"key": name, "source": source, "value": value}
                    )
            self.config.save_setting(section, key, entries)

        table.metadata_changed.connect(save_metadata)
