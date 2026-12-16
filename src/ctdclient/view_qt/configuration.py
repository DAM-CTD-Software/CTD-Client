import smtplib
import webbrowser
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from PySide6.QtWidgets import QMessageBox, QFormLayout, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QScrollArea, QLineEdit, QTextEdit, QSizePolicy
from PySide6.QtCore import Qt, QSize
from ctdclient.definitions import config

class AboutView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        client_docs = "https://dam-ctd-software.github.io/CTD-Client/"
        ctdam_docs = "https://dam-ctd-software.github.io/ctdam/"
        main_layout = QHBoxLayout(self)
        content = QWidget()
        content.setMaximumWidth(760)
        main_layout.addWidget(content)
        layout = QVBoxLayout(content)
        layout.setSpacing(10)
        layout.addStretch(1)
        doc_btns = QHBoxLayout()
        label1 = QLabel("This is the CTD-Client developed at the IOW for the DAM.\nIt is meant to help in and streamline the CTD-Data-Acquisition.\n\nThe documentation can be found here:")
        label1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label1.setWordWrap(True)
        label2 = QLabel("Developed and maintained by Emil Michels, IOW.\nFeel free to contact me anytime.\n")
        label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label2.setWordWrap(True)
        label3 = QLabel("You can send me an email using the following form (and the local email server):")
        label3.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label3.setWordWrap(True)
        
        ctdam_doc_btn = QPushButton("ctdam documentation")
        ctdam_doc_btn.clicked.connect(
            lambda checked=False: webbrowser.open_new_tab(ctdam_docs)
        )
        doc_btns.addWidget(ctdam_doc_btn)

        ctd_client_doc_btn = QPushButton("client documentation")
        ctd_client_doc_btn.clicked.connect(
            lambda checked=False: webbrowser.open_new_tab(client_docs)
        )
        doc_btns.addWidget(ctd_client_doc_btn)

        layout.addWidget(label1) 
        layout.addLayout(doc_btns)
        layout.addWidget(label2)
        layout.addWidget(label3)
        layout.addLayout(self.email_form())
        layout.addStretch(1)

    def email_form(self, parent=None):
        self.entry_name = QLineEdit()
        self.entry_email = QLineEdit()
        self.entry_subject = QLineEdit()
        self.text_message = QTextEdit()

        form_layout = QFormLayout()
        form_layout.addRow("Name:", self.entry_name)
        form_layout.addRow("Email:", self.entry_email)
        form_layout.addRow("Subject:", self.entry_subject)
        form_layout.addRow("Message:", self.text_message)

        layout = QVBoxLayout()
        layout.addLayout(form_layout)
        send_mail_btn = QPushButton("Send")
        send_mail_btn.clicked.connect(
            lambda checked=False: self.send_email()
        )
        layout.addWidget(send_mail_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        return layout

    def send_email(self):
        """Send the email using the local SMTP server."""
        try:
            name = self.entry_name.text().strip()
            email = self.entry_email.text().strip()
            subject = self.entry_subject.text().strip()
            message = self.text_message.toPlainText()
            print(name, email, subject, message)
            msg = MIMEMultipart()
            msg["From"] = config.email_config["smtp_email"]
            msg["To"] = "emil.michels@io-warnemuende.de"
            msg["Subject"] = subject
            body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(
                config.email_config["smtp_server"],
                int(config.email_config["smtp_port"]),
            ) as server:
                server.send_message(msg)

            QMessageBox.information(
                self,
                "Success",
                "Email sent successfully!",
            )
        except Exception as e:
            QMessageBox.information(
                self,
                "Error",
                f"Failed to send email: {e}",
            )