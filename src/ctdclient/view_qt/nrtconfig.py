from datetime import datetime
from pathlib import Path
from PySide6.QtWidgets import QLabel

from ctdclient.definitions import CONFIG_PATH
from ctdclient.qt_toml_editor import TomlEditor


class NRTConfigurator(TomlEditor):
    possible_parameters = (
        "recipient_address",
        "target_file_directory",
        "target_file_suffix",
        "frequency_of_action",
        "geo_filter",
    )
    possible_email_parameters = {
        "open_draft": "false",
        "smtp_server": "",
        "smtp_port": 25,
        "smtp_email": "",
        "subject": "",
        "body": "",
    }
    possible_ftp_parameters = {
        "port": 21,
        "user_name": "",
        "password": "",
        "remote_directory": "",
    }

    def __init__(
        self,
        parent=None,
        config_file=None,
        title: str = "NRT Configuration",
    ):
        super().__init__(
            parent,
            title=title,
            possible_parameters=self.possible_parameters,
            default_dir_to_save_in=CONFIG_PATH,
        )
        if config_file:
            self.load_config(config_file)

    def load_config_specific_data(self, form):
        is_ftp = self.config_data.get("method") == "ftp"
        section = "ftp_info" if is_ftp else "email_info"
        defaults = (
            self.possible_ftp_parameters
            if is_ftp
            else self.possible_email_parameters
        )

        if section not in self.config_data:
            self.config_data[section] = {}

        data = self.config_data[section]
        form.addRow(
            QLabel("FTP configuration" if is_ftp else "Email configuration"),
        )

        for key, default in defaults.items():
            if key not in data:
                data[key] = default
            self.add_field(form, data, key)

    def check_input(self):
        input = self.config_data.get("frequency_of_action", "").strip()

        if not input == "each_processing":
            try:
                datetime.strptime(input, "%H:%M:%S")
            except ValueError:
                self.bad_input_warning(
                    f'Incorrect frequency of action format: {
                        input
                    }. Expected either each_processing or "HH:MM:SS"'
                )
                return False
        # check open_draft
        self.config_data["frequency_of_action"] = input

        is_ftp = self.config_data.get("method") == "ftp"
        section = "ftp_info" if is_ftp else "email_info"
        port_key = "port" if is_ftp else "smtp_port"
        try:
            port = int(self.config_data[section][port_key])
            if not 1 <= port <= 65535:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            self.bad_input_warning("Port must be a number from 1 to 65535.")
            return False
        self.config_data[section][port_key] = port
        return True

    def validate_save_path(self, path):
        if path.parent != CONFIG_PATH:
            self.bad_input_warning(
                f"Save NRT in {CONFIG_PATH} directory"
            )
            return False
        if path.suffix != ".toml" or not path.stem.startswith("nrt_"):
            self.bad_input_warning(
                f"Use a filename starting with nrt_ and ending with .toml for NRT config files."
            )
            return False
        return True