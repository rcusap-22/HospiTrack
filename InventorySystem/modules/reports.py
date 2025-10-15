from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QFrame, QGroupBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem.store_data import store


class ReportsWidget(QWidget):
    def __init__(self):
        super().__init__()
        print("ReportsWidget: Initializing...")
        self.initUI()

    def initUI(self):
        print("ReportsWidget: Building UI...")
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        title = QLabel("System Reports & Statistics")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #333;")
        layout.addWidget(title)

        # Create cards layout
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        # Calculate statistics
        total_requests = len(store.requests)
        approved = len([r for r in store.requests if r["status"] == "Approved"])
        pending = len([r for r in store.requests if r["status"] == "Pending"])
        rejected = len([r for r in store.requests if r["status"] == "Rejected"])

        total_inventory = sum([item["current_stock"] for item in store.inventory.values()])
        low_stock_count = sum(1 for item in store.inventory.values()
                              if item["current_stock"] < item["min_threshold"])

        total_pos = len(store.purchase_orders)
        pending_pos = len([po for po in store.purchase_orders if po["status"] == "Pending"])

        # Requests Card
        requests_card = self.create_stat_card(
            "Supply Requests",
            [
                ("Total Requests", total_requests, "#0078d7"),
                ("Approved", approved, "#27ae60"),
                ("Pending", pending, "#f39c12"),
                ("Rejected", rejected, "#d32f2f")
            ]
        )
        cards_layout.addWidget(requests_card)

        # Inventory Card
        inventory_card = self.create_stat_card(
            "Inventory Status",
            [
                ("Total Items", len(store.inventory), "#0078d7"),
                ("Total Stock Units", total_inventory, "#27ae60"),
                ("Low Stock Items", low_stock_count, "#d32f2f"),
                ("Suppliers", len(store.suppliers), "#666")
            ]
        )
        cards_layout.addWidget(inventory_card)

        # Purchase Orders Card
        po_card = self.create_stat_card(
            "Purchase Orders",
            [
                ("Total POs", total_pos, "#0078d7"),
                ("Pending", pending_pos, "#f39c12"),
                ("Delivered", len([po for po in store.purchase_orders
                                   if po["status"] == "Delivered"]), "#27ae60"),
                ("In Transit", len([po for po in store.purchase_orders
                                    if po["status"] == "In Transit"]), "#3498db")
            ]
        )
        cards_layout.addWidget(po_card)

        layout.addLayout(cards_layout)

        # Additional info section
        info_section = QGroupBox("System Overview")
        info_layout = QVBoxLayout()
        info_layout.setSpacing(15)

        # Request breakdown
        if total_requests > 0:
            approval_rate = (approved / total_requests) * 100
            approval_label = QLabel(f" Approval Rate: {approval_rate:.1f}% ({approved}/{total_requests})")
            approval_label.setStyleSheet("font-size: 14px; color: #333;")
            info_layout.addWidget(approval_label)

        # Inventory health
        if len(store.inventory) > 0:
            health_percentage = ((len(store.inventory) - low_stock_count) / len(store.inventory)) * 100
            health_label = QLabel(
                f"💊 Inventory Health: {health_percentage:.1f}% ({len(store.inventory) - low_stock_count}/{len(store.inventory)} items well-stocked)")
            health_label.setStyleSheet("font-size: 14px; color: #333;")
            info_layout.addWidget(health_label)

        # Low stock warning
        if low_stock_count > 0:
            warning_label = QLabel(f" Warning: {low_stock_count} item(s) below minimum threshold")
            warning_label.setStyleSheet("font-size: 14px; color: #d32f2f; font-weight: bold;")
            info_layout.addWidget(warning_label)

        info_section.setLayout(info_layout)
        layout.addWidget(info_section)

        layout.addStretch()
        self.setLayout(layout)
        print("ReportsWidget: Complete!")

    def create_stat_card(self, title, stats):
        """Create a statistics card with title and multiple stats"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #ddd;
                border-radius: 10px;
                padding: 20px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(15)

        # Title
        title_label = QLabel(title)
        title_font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #0078d7; background-color: transparent; border: none;")
        card_layout.addWidget(title_label)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #ddd; border: none;")
        separator.setFixedHeight(2)
        card_layout.addWidget(separator)

        # Stats
        for stat_name, stat_value, color in stats:
            stat_widget = QWidget()
            stat_layout = QHBoxLayout(stat_widget)
            stat_layout.setContentsMargins(0, 5, 0, 5)

            name_label = QLabel(stat_name)
            name_label.setStyleSheet("font-size: 13px; color: #666; background-color: transparent; border: none;")

            value_label = QLabel(str(stat_value))
            value_font = QFont("Segoe UI", 16, QFont.Weight.Bold)
            value_label.setFont(value_font)
            value_label.setStyleSheet(f"color: {color}; background-color: transparent; border: none;")
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight)

            stat_layout.addWidget(name_label)
            stat_layout.addStretch()
            stat_layout.addWidget(value_label)

            card_layout.addWidget(stat_widget)

        card_layout.addStretch()
        return card