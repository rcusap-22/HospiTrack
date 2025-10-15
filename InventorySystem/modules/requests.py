from PyQt6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QHeaderView, QDialog,
                             QFormLayout, QLineEdit, QComboBox, QTextEdit, QMessageBox)
from PyQt6.QtGui import QColor
import sys
import os

# FIXED: Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem.store_data import store
from datetime import datetime


class CreateRequestDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Request")
        self.setFixedSize(500, 450)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("New Supply Request")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0078d7;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(15)

        # Item dropdown
        self.item_combo = QComboBox()
        self.item_combo.addItems(sorted(store.inventory.keys()))
        self.item_combo.setFixedHeight(40)
        form.addRow("Item:", self.item_combo)

        # Quantity
        self.quantity_input = QLineEdit()
        self.quantity_input.setPlaceholderText("Enter quantity")
        self.quantity_input.setFixedHeight(40)
        form.addRow("Quantity:", self.quantity_input)

        # Priority
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Low", "Medium", "High", "Urgent"])
        self.priority_combo.setCurrentText("Medium")
        self.priority_combo.setFixedHeight(40)
        form.addRow("Priority:", self.priority_combo)

        # Reason
        self.reason_text = QTextEdit()
        self.reason_text.setPlaceholderText("Enter reason for request...")
        self.reason_text.setFixedHeight(100)
        form.addRow("Reason:", self.reason_text)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()

        submit_btn = QPushButton("Submit Request")
        submit_btn.setFixedHeight(45)
        submit_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(45)
        cancel_btn.setStyleSheet("background-color: #666;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(submit_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_data(self):
        return {
            "item": self.item_combo.currentText(),
            "quantity": self.quantity_input.text(),
            "priority": self.priority_combo.currentText(),
            "reason": self.reason_text.toPlainText()
        }


class RequestsWidget(QWidget):
    def __init__(self, role):
        super().__init__()
        self.role = role
        self.current_filter = "All"
        print(f"RequestsWidget: Initializing for role {role}")
        self.initUI()

    def initUI(self):
        print("RequestsWidget: Building UI...")
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header_layout = QHBoxLayout()

        title = QLabel("Requests Management")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #333;")
        header_layout.addWidget(title)

        # Badge counter
        self.badge_label = QLabel()
        self.update_badge()
        header_layout.addWidget(self.badge_label)

        header_layout.addStretch()

        # Filter dropdown
        filter_label = QLabel("Filter:")
        filter_label.setStyleSheet("font-size: 13px;")
        header_layout.addWidget(filter_label)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Pending", "Approved", "Completed", "Rejected"])
        self.filter_combo.setFixedWidth(150)
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        header_layout.addWidget(self.filter_combo)

        # Create button
        if self.role == "nurse":
            create_btn = QPushButton("+ Create Request")
            create_btn.setFixedSize(150, 40)
            create_btn.setStyleSheet("background-color: #27ae60;")
            create_btn.clicked.connect(self.create_request)
            header_layout.addWidget(create_btn)

        layout.addLayout(header_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Item", "Quantity", "Requestor", "Priority", "Status", "Date"])
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Item", "Quantity", "Requestor", "Priority", "Status", "Date"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        header = self.table.horizontalHeader()
        if header:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.load_requests()
        layout.addWidget(self.table)

        # Action buttons (role-based)
        if self.role == "admin":
            btn_layout = QHBoxLayout()

            approve_btn = QPushButton("Approve Selected")
            approve_btn.setFixedHeight(40)
            approve_btn.setStyleSheet("background-color: #27ae60;")
            approve_btn.clicked.connect(self.approve_request)

            reject_btn = QPushButton("Reject Selected")
            reject_btn.setFixedHeight(40)
            reject_btn.setStyleSheet("background-color: #d32f2f;")
            reject_btn.clicked.connect(self.reject_request)

            btn_layout.addWidget(approve_btn)
            btn_layout.addWidget(reject_btn)
            btn_layout.addStretch()

            layout.addLayout(btn_layout)

        self.setLayout(layout)
        print("RequestsWidget: Complete!")

    def mousePressEvent(self, event):

        if not self.table.geometry().contains(event.pos()):
            self.table.clearSelection()
        super().mousePressEvent(event)

    def update_badge(self):
        """Update the badge counter"""
        pending_count = len([r for r in store.requests if r["status"] == "Pending"])
        self.badge_label.setText(f"({pending_count} Pending)")
        self.badge_label.setStyleSheet("font-size: 14px; color: #d32f2f; font-weight: bold; margin-left: 10px;")

    def on_filter_changed(self, filter_text):
        self.current_filter = filter_text
        self.load_requests()

    def load_requests(self):
        print(f"Loading requests... Filter: {self.current_filter}, Role: {self.role}")
        # Filter logic
        filtered_requests = store.requests
        if self.current_filter != "All":
            filtered_requests = [r for r in store.requests if r["status"] == self.current_filter]

        # Role-based filtering (nurses see only their requests)
        if self.role == "nurse":
            filtered_requests = [r for r in filtered_requests if r["requestor"] == "Nurse A"]

        print(f"Filtered requests count: {len(filtered_requests)}")

        self.table.setRowCount(len(filtered_requests))
        for row, req in enumerate(filtered_requests):
            self.table.setItem(row, 0, QTableWidgetItem(req["id"]))
            self.table.setItem(row, 1, QTableWidgetItem(req["item"]))
            self.table.setItem(row, 2, QTableWidgetItem(str(req["quantity"])))
            self.table.setItem(row, 3, QTableWidgetItem(req["requestor"]))
            self.table.setItem(row, 4, QTableWidgetItem(req["priority"]))
            self.table.setItem(row, 5, QTableWidgetItem(req["status"]))
            self.table.setItem(row, 6, QTableWidgetItem(str(req.get("date", "N/A"))))
            # Color code by priority
            priority_item = self.table.item(row, 4)
            if req["priority"] == "Urgent":
                priority_item.setBackground(QColor("#ffebee"))
                priority_item.setForeground(QColor("#c62828"))
            elif req["priority"] == "High":
                priority_item.setBackground(QColor("#fff3e0"))
                priority_item.setForeground(QColor("#e65100"))

            # Color code by status
            status_item = self.table.item(row, 5)
            if req["status"] == "Pending":
                status_item.setBackground(QColor("#fff9c4"))
            elif req["status"] == "Approved":
                status_item.setBackground(QColor("#e8f5e9"))
            elif req["status"] == "Completed":
                status_item.setBackground(QColor("#e3f2fd"))
            elif req["status"] == "Rejected":
                status_item.setBackground(QColor("#ffebee"))

        self.update_badge()
        print("Load requests complete!")

    def create_request(self):
        dialog = CreateRequestDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()

            if not data["quantity"].isdigit() or int(data["quantity"]) <= 0:
                QMessageBox.warning(self, "Invalid Input", "Please enter a valid positive quantity.")
                return

            new_id = store.get_next_request_id()
            requestor = "Nurse A" if self.role == "nurse" else "Admin"
            date = datetime.now().strftime("%Y-%m-%d")

            store.add_request_to_db(new_id, data["item"], int(data["quantity"]),
                                    requestor, data["priority"], date)

            self.load_requests()
            QMessageBox.information(self, "Success", f"Request {new_id} created successfully!")

    def approve_request(self):
        """Approve selected request"""
        selected = self.table.currentRow()
        if selected >= 0:
            req_id = self.table.item(selected, 0).text()

            reply = QMessageBox.question(
                self,
                "Confirm Approval",
                f"Approve request {req_id}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                try:
                    # Update database
                    store.update_request_status(req_id, "Approved")
                    self.load_requests()
                    QMessageBox.information(self, "Success", f"Request {req_id} approved!")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to approve: {str(e)}")
        else:
            QMessageBox.warning(self, "No Selection", "Please select a request to approve.")

    def reject_request(self):
        """Reject selected request"""
        selected = self.table.currentRow()
        if selected >= 0:
            req_id = self.table.item(selected, 0).text()

            reply = QMessageBox.question(
                self,
                "Confirm Rejection",
                f"Reject request {req_id}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                try:
                    # Update database
                    store.update_request_status(req_id, "Rejected")
                    self.load_requests()
                    QMessageBox.information(self, "Success", f"Request {req_id} rejected.")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to reject: {str(e)}")
        else:
            QMessageBox.warning(self, "No Selection", "Please select a request to reject.")