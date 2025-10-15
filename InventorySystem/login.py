from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class LoginWindow(QWidget):
    login_success = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("HospiTrack - Login")
        self.initUI()

    def initUI(self):
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header section
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom: 3px solid #0078d7;
            }
        """)
        header.setFixedHeight(120)
        header_layout = QVBoxLayout(header)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("HospiTrack")
        title_font = QFont("Segoe UI", 32, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #0078d7; background-color: transparent;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Hospital Inventory Management System")
        subtitle.setStyleSheet("color: #666; font-size: 14px; background-color: transparent;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)

        # Center content area
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Login card (removed border styling)
        login_card = QFrame()
        login_card.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
        """)
        login_card.setFixedSize(500, 450)

        card_layout = QVBoxLayout(login_card)
        card_layout.setContentsMargins(50, 50, 50, 50)
        card_layout.setSpacing(25)

        # Login title (removed border)
        login_title = QLabel("Sign In")
        login_title_font = QFont("Segoe UI", 22, QFont.Weight.Bold)
        login_title.setFont(login_title_font)
        login_title.setStyleSheet("color: #333; background-color: transparent; border: none;")
        login_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(login_title)

        # Username
        username_label = QLabel("Username")
        username_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #555; background-color: transparent;")
        card_layout.addWidget(username_label)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Enter your username")
        self.username.setFixedHeight(45)
        card_layout.addWidget(self.username)

        # Password
        password_label = QLabel("Password")
        password_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #555; background-color: transparent;")
        card_layout.addWidget(password_label)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter your password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedHeight(45)
        self.password.returnPressed.connect(self.handle_login)
        card_layout.addWidget(self.password)

        # Login button
        self.login_button = QPushButton("Login")
        self.login_button.setFixedHeight(50)
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #0078d7;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
        """)
        self.login_button.clicked.connect(self.handle_login)
        card_layout.addWidget(self.login_button)

        # Demo credentials
        demo_label = QLabel("Demo Accounts:\nAdmin: admin/admin123 | Nurse: nurse/nurse123")
        demo_label.setStyleSheet("color: #888; font-size: 11px; background-color: transparent; border: none;")
        demo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        demo_label.setWordWrap(True)
        card_layout.addWidget(demo_label)

        content_layout.addWidget(login_card)

        # Assembly
        main_layout.addWidget(header)
        main_layout.addWidget(content_container, 1)

        self.setLayout(main_layout)

    # Change handle_login to:
    def handle_login(self):
        user = self.username.text()
        pwd = self.password.text()

        # Check database
        import pymysql
        db = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="hospitrack"
        )
        cursor = db.cursor()
        cursor.execute("SELECT role FROM users WHERE username=%s AND password=%s", (user, pwd))
        result = cursor.fetchone()
        cursor.close()
        db.close()

        if result:
            role = result[0]
            self.login_success.emit(role)
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid credentials")

    def handle_logout(self):
        print("Logging out...")
        # Import here to avoid circular imports
        from main import AppManager

        # Close current dashboard
        self.close()

        # Create new app manager which will show login
        self.app_manager = AppManager()
        print("Logout complete - new login window created")