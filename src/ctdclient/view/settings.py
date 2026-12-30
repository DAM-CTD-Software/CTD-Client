from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QAbstractScrollArea,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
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
        self.create_profile_label = QLabel("Create Profile")
        self.create_profile_edit = QLineEdit()
        self.create_profile_btn = QPushButton("Create")
        self.important_notice_label = QLabel(
            "Profile name is injected in the file naming "
            "For example, the CTD2 profile could produce "
            "EMB356_011-01_CTD2_0010.cnv."
        )
        self.important_notice_label.setWordWrap(True)

        layout.addWidget(self.select_profile_label, 0, 0)
        layout.addWidget(self.profile_combo_box, 0, 1)
        layout.addWidget(self.profile_delete_btn, 0, 2)
        layout.addWidget(self.create_profile_label, 1, 0)
        layout.addWidget(self.create_profile_edit, 1, 1)
        layout.addWidget(self.create_profile_btn, 1, 2)
        layout.addWidget(self.important_notice_label, 2, 0, 1, 3)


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
        self.proccessing_output_browse = QPushButton("Browse")
        self.proccessing_output_browse.clicked.connect(
            lambda: browse_files(
                self.proccessing_output_edit,
                "Processing file archive",
                dir=True,
            )
        )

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

        self.general = Expert_general()
        self.email = Expert_Email()
        self.meta_injection = Expert_Meta_Injection()

        layout.addWidget(self.general)
        layout.addWidget(self.email)
        layout.addWidget(self.meta_injection)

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

        self.minimum_bottle_difference = QLabel("Minimum bottle difference")
        self.minimum_bottle_difference_edit = QDoubleSpinBox()
        self.minimum_bottle_difference_edit.setDecimals(1)
        self.minimum_bottle_difference_edit.setRange(0.0, 0.5)
        self.minimum_bottle_difference_edit.setSingleStep(0.1)
        self.minimum_bottle_difference_edit.setSpecialValueText("Disabled")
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

        self.sources_pop_up_dialog = ManageSourcesDialog(self)
        self.manage_sources_btn = QPushButton("Manage Sources")
        self.manage_sources_btn.clicked.connect(
            self.sources_pop_up_dialog.open
        )
        self.table = MetadataTable(12, self)
        self.additional_group = QGroupBox("Additional Parameters")
        self.additional_group.setCheckable(True)

        layout.addWidget(self.manage_sources_btn)
        layout.addWidget(self.table)
        layout.addWidget(self.additional_group)

        additional_layout = QVBoxLayout(self.additional_group)
        self.additional_table = MetadataTable(
            0, self.additional_group, dynamic=True
        )
        self.additional_table.setToolTip(
            "Display these values on the Measurement page only. "
            "They are excluded from cast headers."
        )
        self.add_parameter_btn = QPushButton("Add Parameter")
        self.add_parameter_btn.clicked.connect(self.additional_table.add_row)
        self.additional_group.toggled.connect(self.additional_table.setVisible)
        self.additional_group.toggled.connect(
            self.add_parameter_btn.setVisible
        )
        self.additional_group.setChecked(False)

        additional_layout.addWidget(self.additional_table)
        additional_layout.addWidget(self.add_parameter_btn)


class MetadataTable(QTableWidget):
    metadata_changed = Signal()

    def __init__(
        self,
        rows: int,
        parent: QWidget | None = None,
        *,
        dynamic: bool = False,
    ) -> None:
        super().__init__(rows, 4 if dynamic else 3, parent)
        self.dynamic = dynamic
        self.setStyleSheet("QTableWidget::item { padding: 6px 2px; }")
        labels = [
            "Display Name" if dynamic else "Header Key",
            "Source",
            "Value / Address",
        ]
        if dynamic:
            labels.append("")
        self.setHorizontalHeaderLabels(labels)
        self.verticalHeader().hide()
        self.setSizeAdjustPolicy(
            QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents
        )
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        if dynamic:
            header.setSectionResizeMode(
                3, QHeaderView.ResizeMode.ResizeToContents
            )
        header.geometriesChanged.connect(self.resize_header)
        self.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        for row in range(rows):
            self.setup_row(row)
        self.cellChanged.connect(self.metadata_changed)

    def add_row(self) -> None:
        row = self.rowCount()
        self.insertRow(row)
        self.setup_row(row)

    def delete_row(self, row: int) -> None:
        self.removeRow(row)
        self.metadata_changed.emit()

    def setup_row(self, row: int) -> None:
        source = QComboBox()
        source.addItems(["DSHIP", "CTD-Client"])
        self.setCellWidget(row, 1, source)

        address = QLineEdit(placeholderText="DSHIP address")
        field = QComboBox()
        field.addItem("", "")
        field.addItem("Platform", "platform")
        field.addItem("Cast number", "cast_number")
        field.addItem("Operator", "operator")
        field.addItem("WsStartID", "ws_start_id")
        value = QStackedWidget()
        value.addWidget(address)
        value.addWidget(field)
        self.setCellWidget(row, 2, value)

        source.currentIndexChanged.connect(value.setCurrentIndex)
        source.currentIndexChanged.connect(self.metadata_changed)
        address.textChanged.connect(self.metadata_changed)
        field.currentIndexChanged.connect(self.metadata_changed)

        key = QTableWidgetItem("")
        if self.dynamic:
            delete_btn = QPushButton("Delete")
            delete_btn.clicked.connect(lambda: self.delete_row(key.row()))
            self.setCellWidget(row, 3, delete_btn)
        self.setItem(row, 0, key)

    def resize_header(self) -> None:
        header = self.horizontalHeader()
        header.resizeSection(0, header.viewport().width() // 3)


class ManageSourcesDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Manage Sources")
        self.setMinimumWidth(700)
        layout = QVBoxLayout(self)

        # using QTabWidget so that its upgradable in the future with other sources
        tabs = QTabWidget()

        dship = QWidget()
        dship_layout = QVBoxLayout(dship)
        self.dship_base_url = QLineEdit()
        self.dship_fetch_interval = QSpinBox()
        self.dship_fetch_interval.setRange(1, 12)
        self.dship_fetch_interval.setSuffix(" s")
        dship_layout.addWidget(QLabel("DSHIP URL"))
        dship_layout.addWidget(self.dship_base_url)
        dship_layout.addWidget(QLabel("Refresh interval"))
        dship_layout.addWidget(self.dship_fetch_interval)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)

        tabs.addTab(dship, "DSHIP")
        layout.addWidget(tabs)
        layout.addWidget(buttons)


class Expert_Email(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("Email settings", parent)
        layout = QGridLayout(self)

        smtp_server_label = QLabel("SMTP Server: ")
        self.smtp_server_edit = QLineEdit()
        smtp_port = QLabel("SMTP Port: ")
        self.smtp_port_edit = QSpinBox()
        self.smtp_port_edit.setRange(1, 65535)
        smtp_email_label = QLabel("SMTP Email: ")
        self.smtp_email_edit = QLineEdit()

        layout.addWidget(smtp_server_label, 0, 0)
        layout.addWidget(self.smtp_server_edit, 0, 1)
        layout.addWidget(smtp_port, 1, 0)
        layout.addWidget(self.smtp_port_edit, 1, 1)
        layout.addWidget(smtp_email_label, 2, 0)
        layout.addWidget(self.smtp_email_edit, 2, 1)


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
