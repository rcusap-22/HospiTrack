from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTabWidget, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import sys
import os

# Add modules directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'modules'))

print("Dashboard: Starting imports...")

from modules.requests import RequestsWidget


try:
    from modules.inventory import InventoryWidget
    print("✓ InventoryWidget imported")
except Exception as e:
    print(f"✗ InventoryWidget failed: {e}")
    InventoryWidget = None

try:
    from modules.records import RecordsWidget
    print("✓ RecordsWidget imported")
except Exception as e:
    print(f"✗ RecordsWidget failed: {e}")
    RecordsWidget = None

try:
    from modules.reports import ReportsWidget  # NEW: Try importing reports
    print("✓ ReportsWidget imported")
except Exception as e:
    print(f"✗ ReportsWidget failed: {e}")
    ReportsWidget = None


class DashboardWindow(QWidget):
    logout_signal = pyqtSignal()
    def __init__(self, role):
        super().__init__()
        self.role = role
        self.setWindowTitle(f"HospiTrack Dashboard - {role.capitalize()}")
        print(f"Dashboard: Initializing for role {role}")
        self.initUI()

    def initUI(self):
        print("Dashboard: Building UI...")
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top bar
        top_bar = QFrame()
        top_bar.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom: 2px solid #ddd;
            }
        """)
        top_bar.setFixedHeight(80)
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(30, 0, 30, 0)

        # Left: App title and user info
        left_section = QWidget()
        left_layout = QVBoxLayout(left_section)
        left_layout.setSpacing(5)
        left_layout.setContentsMargins(0, 0, 0, 0)

        app_title = QLabel("HospiTrack")
        app_title_font = QFont("Segoe UI", 18, QFont.Weight.Bold)
        app_title.setFont(app_title_font)
        app_title.setStyleSheet("color: #0078d7; background-color: transparent;")

        user_info = QLabel(f"Logged in as: {self.role.capitalize()}")
        user_info.setStyleSheet("color: #666; font-size: 12px; background-color: transparent;")

        left_layout.addWidget(app_title)
        left_layout.addWidget(user_info)

        # Right: Logout button
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.setFixedSize(120, 40)
        self.logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #d32f2f;
            }
            QPushButton:hover {
                background-color: #b71c1c;
            }
        """)
        self.logout_btn.clicked.connect(self.handle_logout)

        top_bar_layout.addWidget(left_section)
        top_bar_layout.addStretch()
        top_bar_layout.addWidget(self.logout_btn)

        # Content area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(20)

        # Welcome message
        welcome = QLabel(f"Welcome to your Dashboard")
        welcome_font = QFont("Segoe UI", 20, QFont.Weight.Bold)
        welcome.setFont(welcome_font)
        welcome.setStyleSheet("color: #333; background-color: transparent;")
        content_layout.addWidget(welcome)

        # Tabs
        print("Dashboard: Creating tabs...")
        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.TabPosition.North)

        # Add tabs with error handling
        tabs_added = 0

        if RequestsWidget:
            try:
                print("Dashboard: Adding Requests tab...")
                self.requests_tab = RequestsWidget(self.role)
                self.tabs.addTab(self.requests_tab, "Requests")
                tabs_added += 1
                print("✓ Requests tab added")
            except Exception as e:
                print(f"✗ Failed to add Requests tab: {e}")

        if InventoryWidget:
            try:
                print("Dashboard: Adding Inventory tab...")
                self.inventory_tab = InventoryWidget(self.role)
                self.tabs.addTab(self.inventory_tab, "Inventory")
                tabs_added += 1
                print("✓ Inventory tab added")
            except Exception as e:
                print(f"✗ Failed to add Inventory tab: {e}")

        if RecordsWidget:
            try:
                print("Dashboard: Adding Records tab...")
                self.records_tab = RecordsWidget(self.role)
                self.tabs.addTab(self.records_tab, "Records")
                tabs_added += 1
                print("✓ Records tab added")
            except Exception as e:
                print(f"✗ Failed to add Records tab: {e}")

        # NEW: Add Reports tab (admin only)
        if ReportsWidget and self.role == "admin":
            try:
                print("Dashboard: Adding Reports tab...")
                self.reports_tab = ReportsWidget()
                self.tabs.addTab(self.reports_tab, "Reports")
                tabs_added += 1
                print("✓ Reports tab added")
            except Exception as e:
                print(f"✗ Failed to add Reports tab: {e}")

        print(f"Dashboard: Total tabs added: {tabs_added}")

        if tabs_added == 0:
            error_label = QLabel(" Error: No modules could be loaded.\nCheck console for details.")
            error_label.setStyleSheet("color: red; font-size: 16px; padding: 50px;")
            error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            content_layout.addWidget(error_label)
        else:
            content_layout.addWidget(self.tabs, 1)

        # Assembly
        main_layout.addWidget(top_bar)
        main_layout.addWidget(content_widget, 1)

        self.setLayout(main_layout)
        print("Dashboard: UI complete!")

    def handle_logout(self):
        print("Dashboard: Logging out...")
        self.logout_signal.emit()