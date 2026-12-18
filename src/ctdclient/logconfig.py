import logging
import mimetypes
import smtplib
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from platformdirs import user_log_dir
from PySide6.QtCore import QObject, Qt, Signal, Slot
from PySide6.QtWidgets import QMessageBox, QWidget

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.definitions import cruise_name


class LoggingConfig(QObject):
    log_message = Signal(object)

    def __init__(
        self,
        root: QWidget,
        config: ConfigurationFile,
        logger_name: str = "ctdclient",
    ):
        super().__init__(root)
        self.root = root
        self.config = config
        self.log_file = Path(user_log_dir("ctdclient")).joinpath(
            "ctdclient.log"
        )
        if not self.log_file.exists():
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.logger_name = logger_name
        self.configure_logging()

    def configure_logging(self):
        # need to explicetly set PIL log level, as it heavily spams when using
        # debug log level
        logging.getLogger("PIL").setLevel(logging.WARNING)
        format = "%(asctime)s - %(name)s - [%(levelname)s] - %(message)s"
        datefmt = "%Y-%m-%d %H:%M:%S"
        debugging = self.config.get_section("settings.expert")["debugging"]
        loglevel = logging.DEBUG if debugging else logging.WARNING

        logging.basicConfig(
            level=loglevel,
            format=format,
            datefmt=datefmt,
            handlers=[logging.FileHandler(self.log_file)],
        )

        self.logger = logging.getLogger(self.logger_name)
        # log to console when not running as exe
        if getattr(sys, "frozen", True):
            sh = logging.StreamHandler()
            sh.setLevel(logging.DEBUG)
            formatter = logging.Formatter("%(name)s - %(message)s")
            sh.setFormatter(formatter)
            logging.getLogger("").addHandler(sh)
        # log to GUI with restricted log level
        self.log_message.connect(
            self.show_log_message, Qt.ConnectionType.QueuedConnection
        )
        handler = self.GuiHandler(self.log_message)
        handler.setLevel(logging.DEBUG if debugging else logging.ERROR)
        logging.getLogger("").addHandler(handler)
        self.destroyed.connect(
            lambda: logging.getLogger("").removeHandler(handler)
        )

    class GuiHandler(logging.Handler):
        """Forward log records to the GUI thread."""

        def __init__(self, signal):
            super().__init__()
            self.signal = signal

        def emit(self, record):
            self.signal.emit(record)

    @Slot(object)
    def show_log_message(self, record):
        dialog = QMessageBox(
            QMessageBox.Icon.Critical,
            f"Log Message: {record.name}: {record.levelname}",
            record.getMessage(),
            QMessageBox.StandardButton.Ok,
            self.root,
        )
        send = dialog.addButton(
            "Send error report as email",
            QMessageBox.ButtonRole.ActionRole,
        )
        dialog.setDefaultButton(QMessageBox.StandardButton.Ok)
        dialog.setEscapeButton(QMessageBox.StandardButton.Ok)
        dialog.exec()
        dialog.deleteLater()
        if dialog.clickedButton() == send:
            self.send_email(record)

    def send_email(self, record):
        try:
            settings = self.config.get_section("settings.expert")
            smtp_server = settings["smtp_server"]
            smtp_port = settings["smtp_port"]
            smtp_email = settings["smtp_email"]
            assert len(smtp_server) and len(str(smtp_port))
            server = smtplib.SMTP(smtp_server, int(smtp_port))
        except (KeyError, AssertionError):
            QMessageBox.critical(
                self.root,
                "No email server configured",
                "Cannot send email, you need to configure the email settings in the Settings correctly.",
            )
            self.logger.error(
                "Could not send email, because of missing smtp server and/or port information."
            )
            return
        except ConnectionRefusedError:
            QMessageBox.critical(
                self.root,
                "Could not reach email server",
                "Cannot send email, as the server refuses a connection",
            )
            self.logger.error(
                "Could not send email, because of wrong smtp server and/or port information."
            )
            return

        msg = EmailMessage()
        timestamp = datetime.now(tz=timezone.utc).strftime("%y-%m-%d %H:%M:%S")
        msg.set_content(
            f"{timestamp} - {record.name} - {record.levelname} - {record.getMessage()}"
        )
        msg["Subject"] = f"CTD-Client Error Log from {cruise_name}"
        msg["From"] = smtp_email
        msg["To"] = "emil.michels@io-warnemuende.de"
        for file in ["ctdclient.toml", "ctdclient.log"]:
            try:
                mime_type, _ = mimetypes.guess_type(file)
                if mime_type is None:
                    mime_type = "application/octet-stream"
                main_type, sub_type = mime_type.split("/", 1)
                with open(file, "rb") as data:
                    msg.add_attachment(
                        data.read(),
                        maintype=main_type,
                        subtype=sub_type,
                        filename=file,
                    )
            except Exception:
                continue
        server.starttls()
        try:
            server.send_message(msg)
        except smtplib.SMTPRecipientsRefused as error:
            self.logger.error(f"Credentials needed to send email: {error}")
        else:
            self.logger.info(f"Email sent to {msg['To']}")
