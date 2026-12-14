from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractScrollArea,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)


class Settings(QWidget):
    """Group the settings controls."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self.profile_settings = Profile()
        self.measurement_settings = Measurement()
        self.proccessing_settings = Proccessing()
        self.expert_settings = Expert()

        layout.addWidget(self.profile_settings)
        layout.addWidget(self.measurement_settings)
        layout.addWidget(self.proccessing_settings)
        layout.addWidget(self.expert_settings)
        layout.addStretch()


class Profile(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Profile settings", parent)
        layout = QGridLayout(self)

        self.select_profile_label = QLabel("Select Profile")
        self.profile_combo_box = QComboBox()
        self.profile_delete_btn = QPushButton("Delete")
        self.profile_delete_btn.setToolTip(
            "Delete the currently selected Profile. This action cannot be reversed. Procceed with caution."
        )
        self.profile_delete_btn.clicked.connect(lambda: delete_profile(self))
        self.create_profile_label = QLabel("Create Profile")
        self.create_profile_edit = QLineEdit()
        self.create_profile_btn = QPushButton("Create")
        self.create_profile_btn.clicked.connect(lambda: create_profile(self))
        self.important_notice_label = QLabel(
            "Important: profile name will be injected into the naming of the proccesing files"
        )

        layout.addWidget(self.select_profile_label, 0, 0)
        layout.addWidget(self.profile_combo_box, 0, 1)
        layout.addWidget(self.profile_delete_btn, 0, 2)
        layout.addWidget(self.create_profile_label, 1, 0)
        layout.addWidget(self.create_profile_edit, 1, 1)
        layout.addWidget(self.create_profile_btn, 1, 2)
        layout.addWidget(self.important_notice_label, 2, 0, 1, 3)

        def create_profile(self):
            profile = self.create_profile_edit.text()
            # creates a a str list of all exisiting profiles
            exisiting_profiles = [
                self.profile_combo_box.itemText(i)
                for i in range(self.profile_combo_box.count())
            ]

            if profile.strip() == "":
                QMessageBox.warning(
                    self,
                    "Cannot create Profile",
                    "Cannot create an empty space profile",
                )
            elif profile.strip() in exisiting_profiles:
                QMessageBox.warning(
                    self,
                    "Cannot create Profile",
                    "Profile with this name already exists",
                )
            else:
                QMessageBox.information(
                    self, "Profile created", "Profile added successfully"
                )
                self.profile_combo_box.addItem(profile.strip())

        def delete_profile(self):
            current_item_index = self.profile_combo_box.currentIndex()
            current_item_text = self.profile_combo_box.currentText()
            item_count = self.profile_combo_box.count()

            if item_count <= 1:
                QMessageBox.warning(
                    self,
                    "Cannot delete Profile",
                    "Profile deletion isnt Available when there is only one Profile",
                )
                return
            elif (
                1 < self.profile_combo_box.count() and 0 <= current_item_index
            ):
                answer = QMessageBox.critical(
                    self,
                    f"Delete {current_item_text}?",
                    f"Are you sure you want to delete {current_item_text}?\nThis action can NOT be undone.",
                    buttons=QMessageBox.StandardButton.Yes
                    | QMessageBox.StandardButton.Cancel,
                )
                if answer == QMessageBox.StandardButton.Yes:
                    self.profile_combo_box.removeItem(current_item_index)


class Measurement(QGroupBox):
    """Provide fields for cast number, position alias, and bottle count."""

    def __init__(self, parent=None) -> None:
        super().__init__("Measurement settings", parent)
        layout = QGridLayout(self)

        self.seasave_psa_label = QLabel("Select Seasave psa file")
        self.seasave_psa_edit = QLineEdit(
            placeholderText="Select a SeaSave PSA file…"
        )
        self.seasave_psa_path = QPushButton("Browse")
        self.seasave_psa_path.clicked.connect(
            lambda: browse_files(
                self.seasave_psa_edit,
                "Seasave psa",
                "SeaSave PSA files (*.psa)",
            )
        )

        self.output_dir_label = QLabel("Select output directory")
        self.output_dir_label.setToolTip(
            "Select the directory where SeaSave saves raw measurement files."
        )
        self.output_dir_edit = QLineEdit(placeholderText="Select a directory…")
        self.output_dir_path = QPushButton("Browse")
        self.output_dir_path.clicked.connect(
            lambda: browse_files(self.output_dir_edit, name="Output", dir=True)
        )

        self.xmlcon_label = QLabel("Select XMLCON file")
        self.xmlcon_edit = QLineEdit(placeholderText="Select a XMLCON file…")
        self.xmlcon_path = QPushButton("Browse")
        self.xmlcon_path.clicked.connect(
            lambda: browse_files(
                self.xmlcon_edit, "XMLCON", "XMLCON file (*.XMLCON)"
            )
        )

        self.cast_number_label = QLabel("Cast Number")
        self.cast_number = QSpinBox()
        self.cast_number.setRange(1, 999999)

        self.override_pos_alias_label = QLabel("Override position alias")
        self.pos_alias_override = QLineEdit()

        self.bottles_label = QLabel("Set Bottles count")
        self.bottles_edit = QSpinBox()
        self.bottles_edit.setRange(0, 999999)

        self.operators = QComboBox()
        self.delete_operator_btn = QPushButton("Delete")
        self.operator_edit = QLineEdit(placeholderText="Operator name")
        self.add_operator_btn = QPushButton("Add")

        layout.addWidget(self.seasave_psa_label, 0, 0)
        layout.addWidget(self.seasave_psa_edit, 0, 1)
        layout.addWidget(self.seasave_psa_path, 0, 2)
        layout.addWidget(self.output_dir_label, 1, 0)
        layout.addWidget(self.output_dir_edit, 1, 1)
        layout.addWidget(self.output_dir_path, 1, 2)
        layout.addWidget(self.xmlcon_label, 2, 0)
        layout.addWidget(self.xmlcon_edit, 2, 1)
        layout.addWidget(self.xmlcon_path, 2, 2)
        layout.addWidget(self.bottles_label, 3, 0)
        layout.addWidget(self.bottles_edit, 3, 1)
        layout.addWidget(self.cast_number_label, 4, 0)
        layout.addWidget(self.cast_number, 4, 1)
        layout.addWidget(self.override_pos_alias_label, 5, 0)
        layout.addWidget(self.pos_alias_override, 5, 1)
        layout.addWidget(QLabel("Operators"), 6, 0)
        layout.addWidget(self.operators, 6, 1)
        layout.addWidget(self.delete_operator_btn, 6, 2)
        layout.addWidget(self.operator_edit, 7, 1)
        layout.addWidget(self.add_operator_btn, 7, 2)


class Proccessing(QGroupBox):
    """Provide a section for processing preferences."""

    def __init__(self, parent=None) -> None:
        super().__init__("Proccessing settings", parent)
        layout = QGridLayout(self)
        self.proccessing_output_label = QLabel("Processing file archive")
        self.proccessing_output_label.setToolTip(
            "Save additional copies of all files used or generated during processing, organized into separate folders by file type. Leave empty to disable archiving."
        )
        self.proccessing_output_edit = QLineEdit()
        self.proccessing_output_browse = QPushButton("browse")

        layout.addWidget(self.proccessing_output_label, 0, 0)
        layout.addWidget(self.proccessing_output_edit, 0, 1)
        layout.addWidget(self.proccessing_output_browse, 0, 2)


class Expert(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Expert settings", parent, checkable=True, checked=False
        )
        self.setObjectName("expertSettings")
        # stylesheet is here temporarly. will move to a global stylesheet later.
        self.setStyleSheet("""
            QGroupBox#expertSettings {
                border: 1px solid red;
                margin-top: 20px;
            }
            QGroupBox#expertSettings::title {
                color: red;
            }
        """)

        self.toggled.connect(self.warning_pop_up)

        layout = QVBoxLayout(self)

        general = Expert_general()
        meta_injection = Expert_Meta_Injection()
        email = Expert_Email()

        layout.addWidget(general)
        layout.addWidget(meta_injection)
        layout.addWidget(email)

    def warning_pop_up(self, checked: bool) -> None:
        if checked:
            QMessageBox.warning(
                self,
                "Expert settings",
                "Changing expert settings can break the app. "
                "Procceed only if you know what you are doing.",
            )


class Expert_general(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("General Settings", parent)
        layout = QGridLayout(self)

        self.seasave_exe_label = QLabel("Select seasave.exe")
        self.seasave_exe_edit = QLineEdit(
            placeholderText="Select seasave.exe location"
        )
        self.seasave_exe_path = QPushButton("Browse")
        self.seasave_exe_path.clicked.connect(
            lambda: browse_files(
                self.seasave_exe_edit,
                name="Select Seasave.exe File",
                suffix="Seasave.exe (*.exe)",
            )
        )

        self.downcast_only_option = QCheckBox("Downcast bottles only option")
        self.downcast_only_option.setToolTip(
            "Makes a Bottles Downcast only option appear in the measurement page. with this option enabled Bottles will only fire during a downcast."
        )
        self.downcast_only_option.setChecked(False)

        self.debugging = QCheckBox("Debugging")
        self.debugging.setToolTip(
            "Enable detailed logging and show extra DSHIP diagnostics. This may produce more pop ups"
        )
        self.debugging.setChecked(False)

        self.minimum_bottle_difference = QLabel("Minimum Bottles difference")
        self.minimum_bottle_difference_edit = QComboBox()
        self.minimum_bottle_difference_edit.addItems(
            ["disabled", "0.1", "0.2", "0.3", "0.4", "0.5"]
        )
        self.minimum_bottle_difference.setToolTip(
            "Pressure separation to apply when two bottles are set to close at the same depth. Set to 0 to disable the adjustment"
        )

        layout.addWidget(self.seasave_exe_label, 0, 0)
        layout.addWidget(self.seasave_exe_edit, 0, 1)
        layout.addWidget(self.seasave_exe_path, 0, 2)
        layout.addWidget(self.downcast_only_option, 1, 0)
        layout.addWidget(self.debugging, 2, 0)
        layout.addWidget(self.minimum_bottle_difference, 3, 0)
        layout.addWidget(self.minimum_bottle_difference_edit, 3, 1)


class Expert_Meta_Injection(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("Metadata Injection Settings", parent)
        self.setToolTip(
            "Configure which metadata to add to CTD cast headers and where to get it, including DSHIP and other sources."
        )
        layout = QVBoxLayout(self)

        table = QTableWidget(self)
        table.setColumnCount(2)
        table.setRowCount(12)
        table.setHorizontalHeaderLabels(["Key Header", "Value/Address"])
        table.verticalHeader().hide()
        table.setSizeAdjustPolicy(
            QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents
        )
        table.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setStretchLastSection(True)
        header.geometriesChanged.connect(
            lambda: header.resizeSection(0, header.viewport().width() // 3)
        )
        layout.addWidget(table)


class Expert_Email(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("Email settings", parent)
        layout = QGridLayout(self)

        smtp_server_label = QLabel("SMTP Server: ")
        smtp_server_edit = QLineEdit()
        smtp_port = QLabel("SMTP Port: ")
        smtp_port_edit = QLineEdit()
        smtp_email_label = QLabel("SMTP Email: ")
        smtp_email_edit = QLineEdit()

        layout.addWidget(smtp_server_label, 0, 0)
        layout.addWidget(smtp_server_edit, 0, 1)
        layout.addWidget(smtp_port, 1, 0)
        layout.addWidget(smtp_port_edit, 1, 1)
        layout.addWidget(smtp_email_label, 2, 0)
        layout.addWidget(smtp_email_edit, 2, 1)


def browse_files(
    edit_QLineEdit: QLineEdit,
    name: str,
    suffix: str = "",
    dir: bool = False,
) -> None:
    """_summary_
    used by all settings options to browse folders and files

    Args:
        edit_QLineEdit (QLineEdit): _description_
        name (str): _description_
        suffix (str, optional): _description_. Defaults to "".
        dir (bool, optional): _description_. Defaults to False.
    """
    if dir:
        path = QFileDialog.getExistingDirectory(caption=name)
    else:
        path, _ = QFileDialog.getOpenFileName(
            caption=name, dir="", filter=suffix
        )

    if path:
        edit_QLineEdit.setText(path)
