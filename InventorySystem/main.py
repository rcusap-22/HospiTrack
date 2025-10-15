import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from login import LoginWindow
# DON'T import dashboard here


class AppManager:
    def __init__(self, app):
        self.app = app
        self.login = None
        self.dashboard = None
        self.show_login()

    def show_login(self):
        print("AppManager: Showing login window")
        if self.dashboard:
            self.dashboard.close()
            self.dashboard = None

        self.login = LoginWindow()
        self.login.login_success.connect(self.open_dashboard)
        self.login.showMaximized()

    def open_dashboard(self, role):
        print(f"AppManager: Opening dashboard for role: {role}")
        import importlib
        dashboard_module = importlib.import_module('dashboard')
        DashboardWindow = dashboard_module.DashboardWindow
        self.dashboard = DashboardWindow(role)
        self.dashboard.logout_signal.connect(self.show_login)
        self.dashboard.showMaximized()
        if self.login:
            self.login.close()
            self.login = None


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # making font global
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # stylesheet
    app.setStyleSheet("""
        QWidget {
            background-color: #f5f5f5;
            color: #333;
        }
        QLineEdit {
            padding: 12px 15px;
            border: 2px solid #ddd;
            border-radius: 6px;
            background-color: white;
            font-size: 13px;
            min-height: 20px;
        }
        QLineEdit:focus {
            border: 2px solid #0078d7;
            background-color: #fff;
        }
        QPushButton {
            background-color: #0078d7;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            font-size: 13px;
            font-weight: bold;
            min-height: 25px;
        }
        QPushButton:hover {
            background-color: #005a9e;
        }
        QPushButton:pressed {
            background-color: #004578;
        }
        QLabel {
            color: #333;
            background-color: transparent;
        }
        QTableWidget {
            border: 1px solid #ddd;
            border-radius: 6px;
            background-color: white;
            gridline-color: #e0e0e0;
            font-size: 12px;
            selection-background-color: #b3d9ff;
            selection-color: #000;
        }
        QTableWidget::item {
            padding: 10px;
        }
        QTableWidget::item:selected {
            background-color: #b3d9ff;
            color: #000;
        }
        QTableWidget::item:hover {
            background-color: #e8f4fd;
        }
        QHeaderView::section {
            background-color: #f0f0f0;
            padding: 12px;
            border: none;
            border-bottom: 2px solid #ddd;
            font-weight: bold;
            font-size: 12px;
        }
        QTabWidget::pane {
            border: 1px solid #ddd;
            border-radius: 6px;
            background-color: white;
        }
        QTabBar::tab {
            background-color: #e8e8e8;
            padding: 12px 24px;
            margin-right: 4px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            font-size: 13px;
        }
        QTabBar::tab:selected {
            background-color: white;
            border-bottom: 3px solid #0078d7;
        }
        QTabBar::tab:hover {
            background-color: #d0d0d0;
        }
        QGroupBox {
            border: 2px solid #ddd;
            border-radius: 8px;
            margin-top: 12px;
            padding: 15px;
            background-color: white;
            font-weight: bold;
            font-size: 13px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 15px;
            padding: 0 8px;
            background-color: white;
        }
        QTextEdit, QComboBox {
            border: 2px solid #ddd;
            border-radius: 6px;
            padding: 10px;
            background-color: white;
            font-size: 12px;
        }
        QTextEdit:focus, QComboBox:focus {
            border: 2px solid #0078d7;
        }
        QComboBox::drop-down {
            border: none;
            width: 30px;
        }
        QComboBox::down-arrow {
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid #666;
            margin-right: 10px;
        }
        QScrollBar:vertical {
            border: none;
            background-color: #f0f0f0;
            width: 12px;
            border-radius: 6px;
        }
        QScrollBar::handle:vertical {
            background-color: #c0c0c0;
            border-radius: 6px;
            min-height: 30px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #a0a0a0;
        }
    """)

    manager = AppManager(app)
    sys.exit(app.exec())