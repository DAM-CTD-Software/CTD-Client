from pathlib import Path

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QMessageBox
from tomlkit.exceptions import TOMLKitError

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.utils import discover_profiles, profile_settings
from ctdclient.view_qt.settings import Profile


class ProfileController:
    """Manage the profile selector and its TOML files."""

    def __init__(self, config: ConfigurationFile, view: Profile) -> None:
        self.config = config
        self.view = view
        self.load_profiles()
        view.profile_combo_box.activated.connect(self.switch_profile)
        view.create_profile_btn.clicked.connect(self.create_profile)
        view.profile_delete_btn.clicked.connect(self.delete_profile)

    def load_profiles(self) -> None:
        active = self.config.path_to_config
        combo = self.view.profile_combo_box
        combo.clear()
        for path in discover_profiles(active.parent):
            combo.addItem(path.stem, path)
        combo.setCurrentText(active.stem)

    def switch_profile(self) -> None:
        combo = self.view.profile_combo_box
        path = combo.currentData()
        if path == self.config.path_to_config:
            return

        try:
            ConfigurationFile(path)
        except (OSError, TOMLKitError, UnicodeError) as error:
            QMessageBox.warning(self.view, "Cannot load profile", str(error))
            combo.setCurrentText(self.config.path_to_config.stem)
            return

        QMessageBox.information(
            self.view,
            "Switch profile",
            f"CTD-Client will close. You must reopen it to use {path.stem}.",
        )
        self.save_profile_and_quit(path)

    def save_profile_and_quit(self, path: Path) -> None:
        settings = profile_settings(path.parent)
        settings.setValue("last_profile", path.name)
        settings.sync()
        if settings.status() != QSettings.Status.NoError:
            QMessageBox.warning(
                self.view, "Cannot save profile selection", settings.fileName()
            )
            if self.config.path_to_config.exists():
                self.view.profile_combo_box.setCurrentText(
                    self.config.path_to_config.stem
                )
                return
        QApplication.quit()

    def create_profile(self) -> None:
        combo = self.view.profile_combo_box
        source = combo.currentData()
        name = self.view.create_profile_edit.text().strip()
        if (
            not name
            or Path(name).name != name
            or any(c in name for c in "\\:")
        ):
            QMessageBox.warning(
                self.view,
                "Cannot create profile",
                "Enter a valid profile name.",
            )
            return

        path = source.parent / f"{name}.toml"
        try:
            contents = source.read_bytes()
            with path.open("xb") as file:
                file.write(contents)
        except FileExistsError:
            QMessageBox.warning(
                self.view,
                "Cannot create profile",
                "That profile already exists.",
            )
            return
        except OSError as error:
            QMessageBox.warning(self.view, "Cannot create profile", str(error))
            return

        combo.addItem(name, path)
        self.view.create_profile_edit.clear()

    def delete_profile(self) -> None:
        combo = self.view.profile_combo_box
        path = combo.currentData()
        remaining = discover_profiles(path.parent)
        if path not in remaining or len(remaining) <= 1:
            QMessageBox.warning(
                self.view,
                "Cannot delete profile",
                "Keep at least one profile.",
            )
            return

        remaining.remove(path)
        active = path == self.config.path_to_config
        message = f"Permanently delete {path.name}? This cannot be undone."
        if active:
            message += f"\nCTD-Client will close. Reopen it to use {remaining[0].stem}."

        answer = QMessageBox.critical(
            self.view,
            f"Delete {path.stem}?",
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            if active:
                ConfigurationFile(remaining[0])
            path.unlink()
        except (OSError, TOMLKitError, UnicodeError) as error:
            QMessageBox.warning(self.view, "Cannot delete profile", str(error))
            return

        if active:
            self.save_profile_and_quit(remaining[0])
        else:
            self.load_profiles()
