import logging

import requests
from PySide6.QtCore import QCoreApplication, QObject, QThread, QTimer

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.model.sources.dship import DshipSource
from ctdclient.view.mainWindow import MainWindow

logger = logging.getLogger(__name__)


class DshipWorker(QThread):
    """Fetch one round of DSHIP values without blocking the GUI."""

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self.source = DshipSource()
        self.base_url = ""
        self.addresses: list[str] = []
        self.values: dict[str, str] = {}

    def run(self) -> None:
        try:
            self.values = self.source.fetch(self.base_url, self.addresses)
        except requests.RequestException as error:
            logger.debug("DSHIP is not reachable: %s", error)
            self.values = {}


class MetadataController(QObject):
    """Collect the metadata values and show them in the live view."""

    def __init__(self, config: ConfigurationFile, window: MainWindow) -> None:
        super().__init__(window)
        self.config = config
        measurement = window.settings_window.measurement_settings
        metadata = window.settings_window.expert_settings.meta_injection
        self.live_view = window.measurements_window.live_view
        self.operator = window.measurements_window.operator
        self.cast_number = measurement.cast_number

        for signal in (
            metadata.table.metadata_changed,
            metadata.additional_table.metadata_changed,
            metadata.additional_group.toggled,
            measurement.pos_alias_override.textChanged,
            self.operator.currentTextChanged,
            self.cast_number.valueChanged,
        ):
            signal.connect(self.update_live_view)

        self.worker = DshipWorker(self)
        self.worker.finished.connect(self.update_live_view)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.fetch_dship)
        interval = metadata.sources_pop_up_dialog.dship_fetch_interval
        interval.valueChanged.connect(
            lambda seconds: self.timer.setInterval(seconds * 1000)
        )
        self.timer.start(interval.value() * 1000)
        QCoreApplication.instance().aboutToQuit.connect(self.stop)

        self.update_live_view()
        self.fetch_dship()

    def fetch_dship(self) -> None:
        if self.worker.isRunning():
            return
        injected, additional = self.get_rows()
        self.worker.base_url = self.config.get_setting(
            "settings.sources.DSHIP", "base_url"
        )
        self.worker.addresses = [
            str(row["value"])
            for row in injected + additional
            if row["source"] == "DSHIP" and row["value"]
        ]
        self.worker.start()

    def stop(self) -> None:
        self.timer.stop()
        self.worker.wait()

    def get_rows(self) -> tuple[list[dict], list[dict]]:
        """Get the header rows and the rows that are only displayed."""
        settings = self.config.get_section("settings.expert")
        additional = []
        if settings["show_additional_parameters"]:
            additional = list(settings["additional_parameters"])
        return list(settings["metadata_injection"]), additional

    def get_source_values(self) -> dict[str, dict[str, str]]:
        cast = self.cast_number.value()
        dship_values = dict(self.worker.values)
        alias = self.config.get_setting(
            "settings.measurement", "position_alias_override"
        ).strip()
        if alias:
            dship_values["Web.PUP.NextWPName"] = alias
        return {
            "CTD-Client": {
                "platform": self.config.path_to_config.stem,
                "cast_number": f"{cast:04d}",
                "operator": self.operator.currentText(),
                "ws_start_id": str(cast * 25 + 1),
            },
            "DSHIP": dship_values,
        }

    def resolve(self, rows: list[dict]) -> list[tuple[str, str]]:
        """Pair each configured name with its current value."""
        values = self.get_source_values()
        return [
            (row["key"], values[row["source"]].get(row["value"], ""))
            for row in rows
            if row["key"]
        ]

    def update_live_view(self) -> None:
        injected, additional = self.get_rows()
        self.live_view.show_values(
            self.resolve(injected), self.resolve(additional)
        )
