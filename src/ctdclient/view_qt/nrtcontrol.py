from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
    QMessageBox,
)
from ctdclient.view_qt.nrtconfig import NRTConfigurator
from ctdclient.model.near_real_time_publication import (
    NearRealTimeTarget,
    NRTList,
)
from ctdclient.controller.nrtcontroller import NRTController
from ctdclient.definitions import config


class NRTTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.callbacks = {}
        self._dialog = None
        self.configuration = config
        self.padx = 5
        self.pady = 5
        self.setObjectName("ctdWidget")
        self.setStyleSheet(
            """
            QWidget#ctdWidget {
                background-color: transparent;
                border: 0px solid #1a1a1a;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(self.padx, self.pady, self.padx, self.pady)

        buttons = QVBoxLayout()
        new_nrt = QPushButton("Create new NRT publication")
        new_ftp = QPushButton("Create FTP NRT publication")

        new_nrt.clicked.connect(
            lambda checked=False: self.open_template(ftp=False)
        )
        new_ftp.clicked.connect(
            lambda checked=False: self.open_template(ftp=True)
        )

        buttons.addWidget(new_nrt)
        buttons.addWidget(new_ftp)
        layout.addLayout(buttons)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)
        self.instantiate([])
        self.model = NRTList()
        self.controller = NRTController(
            config,
            self.model,
            self,
        )

        app = QApplication.instance()
        app.aboutToQuit.connect(self.shutdown)

    def add_callback(self, key, method):
        self.callbacks[key] = method

    def call_callback(self, key, *args):
        try:
            return self.callbacks[key](*args)
        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))
            return None

    def reload(self):
        self.call_callback("update_nrts")

    def instantiate(self, nrt_list: list):
        # clean slate before refilling the frame
        old_content = self.scroll_area.takeWidget()
        if old_content is not None:
            old_content.deleteLater()

        content = QWidget()
        entries = QVBoxLayout(content)
        entries.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_area.setWidget(content)

        if not nrt_list:
            entries.addWidget(QLabel("No NRT publications found."))

        for nrt in nrt_list:
            self.create_nrt_overview(nrt, entries)

    def open_template(self, ftp=False):
        callback = "get_ftp_template" if ftp else "get_template"
        template = self.call_callback(callback)
        if template is not None:
            self.open_config(template)

    def create_nrt_overview(self, nrt: NearRealTimeTarget, entries):
        row_Widget = QWidget()
        row = QHBoxLayout(row_Widget)

        name = QLabel(nrt.name)
        status = QLabel()
        edit_button = QPushButton("Open config")
        toggle_button = QPushButton()
        send_button = QPushButton("Send now")
        delete_button = QPushButton("Delete")

        self.toggle_activity_state(nrt, status, toggle_button)

        edit_button.clicked.connect(
            lambda checked=False: self.open_config(nrt)
        )
        toggle_button.clicked.connect(
            lambda checked=False: self.call_callback(
                "toggle_activity", nrt, status, toggle_button
            )
        )
        send_button.clicked.connect(
            lambda checked=False: self.call_callback(
                "send_ftp" if nrt.method == "ftp" else "send_email", nrt
            )
        )
        delete_button.clicked.connect(
            lambda checked=False: self.call_callback("delete_nrt", nrt)
        )

        row.addWidget(name, 1)
        row.addWidget(status)
        row.addWidget(edit_button)
        row.addWidget(toggle_button)
        row.addWidget(send_button)
        row.addWidget(delete_button)
        entries.addWidget(row_Widget)

    def toggle_activity_state(self, nrt, status_line, status_button):
        status_line.setText("Active" if nrt.active else "Inactive")
        color = "green" if nrt.active else "red"
        status_line.setStyleSheet(f"color: {color};")
        status_button.setText("Deactivate" if nrt.active else "Activate")

    def open_config(self, nrt):
        if self._dialog is not None:
            self._dialog.raise_()
            self._dialog.activateWindow()
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"NRT configuration of {nrt.file_path}")
        dialog.resize(700, 850)

        layout = QVBoxLayout(dialog)
        editor = NRTConfigurator(
            dialog,
            config_file=nrt.file_path,
            title=(
                "FTP NRT Configuration"
                if nrt.method == "ftp"
                else "NRT Configuration"
            ),
        )
        layout.addWidget(editor)
        if editor.file_path is None:
            dialog.deleteLater()
            self.reload()
            return
        editor.saved.connect(lambda filename: dialog.accept())
        editor.cancelled.connect(lambda: dialog.reject())
        dialog.finished.connect(self.editor_closed)

        self._dialog = dialog
        dialog.open()

    def editor_closed(self, result):
        dialog = self._dialog
        self._dialog = None
        if dialog is not None:
            dialog.deleteLater()
        self.reload()

    def shutdown(self):
        self.model.kill_processes()
        config.write()
