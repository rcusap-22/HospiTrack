from PyQt6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QHeaderView, QComboBox, QPushButton, QDialog,
                             QFormLayout, QLineEdit, QMessageBox, QDateEdit)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QColor
import sys
import os

# FIXED: Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem.store_data import store


class CreatePODialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Purchase Order")
        self.setFixedSize(500, 450)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("New Purchase Order")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0078d7;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(15)

        # Supplier dropdown
        self.supplier_combo = QComboBox()
        active_suppliers = [s["name"] for s in store.suppliers if s["status"] == "Active"]
        self.supplier_combo.addItems(active_suppliers)
        self.supplier_combo.setFixedHeight(40)
        form.addRow("Supplier:", self.supplier_combo)

        # Date picker
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setFixedHeight(40)
        form.addRow("Date:", self.date_edit)

        # Amount
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Enter amount (e.g., 1200)")
        self.amount_input.setFixedHeight(40)
        form.addRow("Amount ($):", self.amount_input)

        # Items (optional notes)
        self.items_input = QLineEdit()
        self.items_input.setPlaceholderText("Brief description of items")
        self.items_input.setFixedHeight(40)
        form.addRow("Items:", self.items_input)

        layout.addLayout(form)

        # Info note
        info_label = QLabel("Note: New purchase orders start with 'Pending' status")
        info_label.setStyleSheet("font-size: 11px; color: #666;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # Buttons
        btn_layout = QHBoxLayout()

        create_btn = QPushButton("Create PO")
        create_btn.setFixedHeight(45)
        create_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(45)
        cancel_btn.setStyleSheet("background-color: #666;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(create_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_data(self):
        return {
            "supplier": self.supplier_combo.currentText(),
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
            "amount": self.amount_input.text(),
            "items": self.items_input.text()
        }


class RecordsWidget(QWidget):
    def __init__(self, role):
        super().__init__()
        self.role = role
        self.current_filter = "All"
        print(f"RecordsWidget: Initializing for role {role}")
        self.initUI()

    def initUI(self):
        print("RecordsWidget: Building UI...")
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header_layout = QHBoxLayout()

        title = QLabel("Purchase Orders & Records")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #333;")
        header_layout.addWidget(title)

        # Pending badge
        self.badge_label = QLabel()
        self.update_badge()
        header_layout.addWidget(self.badge_label)

        header_layout.addStretch()

        # Filter
        filter_label = QLabel("Status:")
        header_layout.addWidget(filter_label)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Pending", "In Transit", "Delivered", "Cancelled"])
        self.filter_combo.setFixedWidth(150)
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        header_layout.addWidget(self.filter_combo)

        # Create PO button (admin/supply officer only)
        if self.role in ["admin", "supply_officer"]:
            create_po_btn = QPushButton("+ Create PO")
            create_po_btn.setFixedSize(130, 40)
            create_po_btn.setStyleSheet("background-color: #27ae60;")
            create_po_btn.clicked.connect(self.create_purchase_order)
            header_layout.addWidget(create_po_btn)

        layout.addLayout(header_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["PO Number", "Supplier", "Date", "Amount", "Status"])
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["PO Number", "Supplier", "Date", "Amount", "Status"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        header = self.table.horizontalHeader()
        if header:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.load_records()
        layout.addWidget(self.table)

        # Action buttons for admin
        if self.role == "admin":
            btn_layout = QHBoxLayout()

            transit_btn = QPushButton("Mark In Transit")
            transit_btn.setFixedHeight(40)
            transit_btn.setStyleSheet("background-color: #f39c12;")
            transit_btn.clicked.connect(self.mark_in_transit)

            delivered_btn = QPushButton("Mark Delivered")
            delivered_btn.setFixedHeight(40)
            delivered_btn.setStyleSheet("background-color: #27ae60;")
            delivered_btn.clicked.connect(self.mark_delivered)

            cancel_btn = QPushButton("Cancel PO")
            cancel_btn.setFixedHeight(40)
            cancel_btn.setStyleSheet("background-color: #d32f2f;")
            cancel_btn.clicked.connect(self.cancel_po)

            btn_layout.addWidget(transit_btn)
            btn_layout.addWidget(delivered_btn)
            btn_layout.addWidget(cancel_btn)
            btn_layout.addStretch()

            layout.addLayout(btn_layout)

        self.setLayout(layout)
        print("RecordsWidget: Complete!")

    def mousePressEvent(self, event):
        """Clear table selection when clicking outside the table"""
        if not self.table.geometry().contains(event.pos()):
            self.table.clearSelection()
        super().mousePressEvent(event)

    def update_badge(self):
        """Update pending orders badge"""
        pending_count = len([po for po in store.purchase_orders if po["status"] == "Pending"])
        self.badge_label.setText(f"({pending_count} Pending)")
        self.badge_label.setStyleSheet("font-size: 14px; color: #f39c12; font-weight: bold; margin-left: 10px;")

    def on_filter_changed(self, filter_text):
        self.current_filter = filter_text
        self.load_records()

    def load_records(self):
        print(f"Loading records... Filter: {self.current_filter}")
        # Filter logic
        filtered_orders = store.purchase_orders
        if self.current_filter != "All":
            filtered_orders = [po for po in store.purchase_orders if po["status"] == self.current_filter]

        print(f"Filtered orders count: {len(filtered_orders)}")

        self.table.setRowCount(len(filtered_orders))
        for row, order in enumerate(filtered_orders):
            self.table.setItem(row, 0, QTableWidgetItem(order["po"]))
            self.table.setItem(row, 1, QTableWidgetItem(order["supplier"]))
            self.table.setItem(row, 2, QTableWidgetItem(order["date"]))
            self.table.setItem(row, 3, QTableWidgetItem(order["amount"]))
            self.table.setItem(row, 4, QTableWidgetItem(order["status"]))

            # Color code by status
            status_item = self.table.item(row, 4)
            if order["status"] == "Pending":
                status_item.setBackground(QColor("#fff9c4"))
                status_item.setForeground(QColor("#f57c00"))
            elif order["status"] == "In Transit":
                status_item.setBackground(QColor("#e3f2fd"))
                status_item.setForeground(QColor("#1976d2"))
            elif order["status"] == "Delivered":
                status_item.setBackground(QColor("#e8f5e9"))
                status_item.setForeground(QColor("#388e3c"))
            elif order["status"] == "Cancelled":
                status_item.setBackground(QColor("#ffebee"))
                status_item.setForeground(QColor("#d32f2f"))

        self.update_badge()
        print("Load records complete!")

    def create_purchase_order(self):
        dialog = CreatePODialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()

            # Validation
            if not data["amount"].replace(".", "", 1).isdigit() or float(data["amount"]) <= 0:
                QMessageBox.warning(self, "Invalid Input", "Please enter a valid positive amount.")
                return

            # Generate new PO number
            new_po = f"PO{str(len(store.purchase_orders) + 1).zfill(3)}"

            new_order = {
                "po": new_po,
                "supplier": data["supplier"],
                "date": data["date"],
                "amount": f"${float(data['amount']):,.0f}",
                "status": "Pending"
            }

            store.add_purchase_order(new_order)
            self.load_records()

            QMessageBox.information(self, "Success", f"Purchase Order {new_po} created successfully!")

    def mark_in_transit(self):
        selected = self.table.currentRow()
        if selected >= 0:
            po_number = self.table.item(selected, 0).text()
            for po in store.purchase_orders:
                if po["po"] == po_number:
                    if po["status"] != "Pending":
                        QMessageBox.warning(self, "Invalid Status", "Only pending orders can be marked in transit.")
                        return

                    reply = QMessageBox.question(self, "Confirm Status Change",
                                                 f"Mark {po_number} as In Transit?",
                                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                    if reply == QMessageBox.StandardButton.Yes:
                        store.update_po_status(po_number, "In Transit")
                        self.load_records()
                        QMessageBox.information(self, "Success", f"{po_number} marked as In Transit!")
                    break
        else:
            QMessageBox.warning(self, "No Selection", "Please select a purchase order.")

    def mark_delivered(self):
        selected = self.table.currentRow()
        if selected >= 0:
            po_number = self.table.item(selected, 0).text()
            for po in store.purchase_orders:
                if po["po"] == po_number:
                    if po["status"] == "Cancelled":
                        QMessageBox.warning(self, "Invalid Status", "Cancelled orders cannot be marked as delivered.")
                        return

                    reply = QMessageBox.question(self, "Confirm Delivery",
                                                 f"Mark {po_number} as Delivered?",
                                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                    if reply == QMessageBox.StandardButton.Yes:
                        store.update_po_status(po_number, "Delivered")
                        self.load_records()
                        QMessageBox.information(self, "Success", f"{po_number} delivered!")
                    break
        else:
            QMessageBox.warning(self, "No Selection", "Please select a purchase order.")

    def cancel_po(self):
        selected = self.table.currentRow()
        if selected >= 0:
            po_number = self.table.item(selected, 0).text()
            for po in store.purchase_orders:
                if po["po"] == po_number:
                    if po["status"] == "Delivered":
                        QMessageBox.warning(self, "Cannot Cancel", "Delivered orders cannot be cancelled.")
                        return

                    reply = QMessageBox.question(self, "Confirm Cancellation",
                                                 f"Cancel purchase order {po_number}?\nThis action cannot be undone.",
                                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                    if reply == QMessageBox.StandardButton.Yes:
                        store.update_po_status(po_number, "Cancelled")
                        self.load_records()
                        QMessageBox.information(self, "Cancelled", f"{po_number} has been cancelled.")
                    break
        else:
            QMessageBox.warning(self, "No Selection", "Please select a purchase order to cancel.")