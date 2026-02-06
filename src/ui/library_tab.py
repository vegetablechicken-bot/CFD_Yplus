# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QDialog,
    QLabel,
    QLineEdit,
    QDoubleSpinBox,
    QComboBox,
    QMessageBox,
    QGroupBox,
    QTabWidget,
    QTextEdit,
)
from src.utils.storage import StorageManager


class AddLibraryDialog(QDialog):
    """添加/編輯參數庫項目的對話框"""

    def __init__(self, parent=None, item=None):
        super().__init__(parent)
        self.item = item
        self.initUI()

        if item:
            self.load_item(item)

    def initUI(self):
        """初始化 UI"""
        layout = QVBoxLayout()

        # 項目類型
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("項目類型:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["流體", "材質"])
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        type_layout.addWidget(self.type_combo)
        layout.addLayout(type_layout)

        # 名稱
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("名稱:"))
        self.name_input = QLineEdit()
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)

        # 流體參數組
        self.fluid_group = QGroupBox("流體參數")
        fluid_layout = QVBoxLayout()

        # 密度
        density_layout = QHBoxLayout()
        density_layout.addWidget(QLabel("密度 (kg/m³):"))
        self.density_input = QDoubleSpinBox()
        self.density_input.setRange(0, 10000)
        self.density_input.setDecimals(2)
        density_layout.addWidget(self.density_input)
        fluid_layout.addLayout(density_layout)

        # 動力黏度
        mu_layout = QHBoxLayout()
        mu_layout.addWidget(QLabel("動力黏度 (Pa·s):"))
        self.mu_input = QLineEdit()
        mu_layout.addWidget(self.mu_input)
        fluid_layout.addLayout(mu_layout)

        # 運動黏度
        nu_layout = QHBoxLayout()
        nu_layout.addWidget(QLabel("運動黏度 (m²/s):"))
        self.nu_input = QLineEdit()
        nu_layout.addWidget(self.nu_input)
        fluid_layout.addLayout(nu_layout)

        self.fluid_group.setLayout(fluid_layout)
        layout.addWidget(self.fluid_group)

        # 材質參數組
        self.material_group = QGroupBox("材質參數")
        material_layout = QVBoxLayout()

        # 密度
        mat_density_layout = QHBoxLayout()
        mat_density_layout.addWidget(QLabel("密度 (kg/m³):"))
        self.mat_density_input = QDoubleSpinBox()
        self.mat_density_input.setRange(0, 10000)
        self.mat_density_input.setDecimals(2)
        mat_density_layout.addWidget(self.mat_density_input)
        material_layout.addLayout(mat_density_layout)

        # 熱傳導係數
        thermal_layout = QHBoxLayout()
        thermal_layout.addWidget(QLabel("熱傳導係數 (W/(m·K)):"))
        self.thermal_input = QDoubleSpinBox()
        self.thermal_input.setRange(0, 500)
        self.thermal_input.setDecimals(2)
        thermal_layout.addWidget(self.thermal_input)
        material_layout.addLayout(thermal_layout)

        self.material_group.setLayout(material_layout)
        layout.addWidget(self.material_group)

        # 備註
        notes_layout = QHBoxLayout()
        notes_layout.addWidget(QLabel("備註:"))
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_input)
        layout.addLayout(notes_layout)

        # 按鈕
        button_layout = QHBoxLayout()
        ok_btn = QPushButton("確定")
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.setWindowTitle("添加/編輯參數庫項目")
        self.material_group.setVisible(False)

    def on_type_changed(self):
        """類型變更時更新顯示"""
        is_fluid = self.type_combo.currentText() == "流體"
        self.fluid_group.setVisible(is_fluid)
        self.material_group.setVisible(not is_fluid)

    def load_item(self, item):
        """加載項目數據"""
        self.name_input.setText(item.get("name", ""))

        if item.get("type") == "fluid":
            self.type_combo.setCurrentText("流體")
            self.density_input.setValue(item.get("density", 0))
            self.mu_input.setText(str(item.get("dynamic_viscosity", "")))
            self.nu_input.setText(str(item.get("kinematic_viscosity", "")))
        else:
            self.type_combo.setCurrentText("材質")
            self.mat_density_input.setValue(item.get("density", 0))
            self.thermal_input.setValue(item.get("thermal_conductivity", 0))

        self.notes_input.setText(item.get("notes", ""))

    def get_data(self):
        """獲取輸入數據"""
        item_type = "fluid" if self.type_combo.currentText() == "流體" else "material"

        data = {
            "type": item_type,
            "name": self.name_input.text(),
            "notes": self.notes_input.toPlainText(),
        }

        if item_type == "fluid":
            data["density"] = self.density_input.value()
            data["dynamic_viscosity"] = (
                float(self.mu_input.text()) if self.mu_input.text() else 0
            )
            data["kinematic_viscosity"] = (
                float(self.nu_input.text()) if self.nu_input.text() else 0
            )
        else:
            data["density"] = self.mat_density_input.value()
            data["thermal_conductivity"] = self.thermal_input.value()

        return data


class LibraryTab(QWidget):
    """參數庫管理標籤頁"""

    def __init__(self):
        super().__init__()
        self.storage = StorageManager()
        self.initUI()
        self.refresh_tables()

    def initUI(self):
        """初始化 UI"""
        main_layout = QVBoxLayout()

        # 分頁標籤
        self.tab_widget = QTabWidget()

        # 流體參數頁面
        fluid_widget = QWidget()
        fluid_layout = QVBoxLayout()

        self.fluid_table = QTableWidget()
        self.fluid_table.setColumnCount(5)
        self.fluid_table.setHorizontalHeaderLabels(
            ["名稱", "密度 (kg/m³)", "動力黏度 (Pa·s)", "運動黏度 (m²/s)", "操作"]
        )
        self.fluid_table.setMinimumHeight(200)
        fluid_layout.addWidget(self.fluid_table)

        fluid_button_layout = QHBoxLayout()
        add_fluid_btn = QPushButton("添加流體")
        add_fluid_btn.clicked.connect(self.on_add_fluid)
        fluid_button_layout.addWidget(add_fluid_btn)

        refresh_fluid_btn = QPushButton("刷新")
        refresh_fluid_btn.clicked.connect(self.refresh_tables)
        fluid_button_layout.addWidget(refresh_fluid_btn)

        fluid_layout.addLayout(fluid_button_layout)
        fluid_widget.setLayout(fluid_layout)
        self.tab_widget.addTab(fluid_widget, "流體參數庫")

        # 材質參數頁面
        material_widget = QWidget()
        material_layout = QVBoxLayout()

        self.material_table = QTableWidget()
        self.material_table.setColumnCount(4)
        self.material_table.setHorizontalHeaderLabels(
            ["名稱", "密度 (kg/m³)", "熱傳導係數 (W/(m·K))", "操作"]
        )
        self.material_table.setMinimumHeight(200)
        material_layout.addWidget(self.material_table)

        material_button_layout = QHBoxLayout()
        add_material_btn = QPushButton("添加材質")
        add_material_btn.clicked.connect(self.on_add_material)
        material_button_layout.addWidget(add_material_btn)

        refresh_material_btn = QPushButton("刷新")
        refresh_material_btn.clicked.connect(self.refresh_tables)
        material_button_layout.addWidget(refresh_material_btn)

        material_layout.addLayout(material_button_layout)
        material_widget.setLayout(material_layout)
        self.tab_widget.addTab(material_widget, "材質參數庫")

        main_layout.addWidget(self.tab_widget)
        self.setLayout(main_layout)

    def refresh_tables(self):
        """刷新參數庫表格"""
        self.refresh_fluid_table()
        self.refresh_material_table()

    def refresh_fluid_table(self):
        """刷新流體表格"""
        fluids = self.storage.get_library_items("fluid")

        self.fluid_table.setRowCount(len(fluids))

        for row, fluid in enumerate(fluids):
            # 名稱
            name_item = QTableWidgetItem(fluid.get("name", ""))
            self.fluid_table.setItem(row, 0, name_item)

            # 密度
            density_item = QTableWidgetItem(f"{fluid.get('density', 0):.2f}")
            self.fluid_table.setItem(row, 1, density_item)

            # 動力黏度
            mu = fluid.get("dynamic_viscosity", 0)
            mu_item = QTableWidgetItem(f"{mu:.6e}")
            self.fluid_table.setItem(row, 2, mu_item)

            # 運動黏度
            nu = fluid.get("kinematic_viscosity", 0)
            nu_item = QTableWidgetItem(f"{nu:.6e}")
            self.fluid_table.setItem(row, 3, nu_item)

            # 操作按鈕
            op_layout = QHBoxLayout()
            edit_btn = QPushButton("編輯")
            edit_btn.clicked.connect(
                lambda checked, fid=fluid.get("id"): self.on_edit_fluid(fid)
            )

            delete_btn = QPushButton("刪除")
            delete_btn.clicked.connect(
                lambda checked, fid=fluid.get("id"): self.on_delete_fluid(fid)
            )

            op_widget = QWidget()
            op_layout.addWidget(edit_btn)
            op_layout.addWidget(delete_btn)
            op_widget.setLayout(op_layout)
            self.fluid_table.setCellWidget(row, 4, op_widget)

        self.fluid_table.resizeColumnsToContents()

    def refresh_material_table(self):
        """刷新材質表格"""
        materials = self.storage.get_library_items("material")

        self.material_table.setRowCount(len(materials))

        for row, material in enumerate(materials):
            # 名稱
            name_item = QTableWidgetItem(material.get("name", ""))
            self.material_table.setItem(row, 0, name_item)

            # 密度
            density_item = QTableWidgetItem(f"{material.get('density', 0):.2f}")
            self.material_table.setItem(row, 1, density_item)

            # 熱傳導係數
            thermal_item = QTableWidgetItem(
                f"{material.get('thermal_conductivity', 0):.2f}"
            )
            self.material_table.setItem(row, 2, thermal_item)

            # 操作按鈕
            op_layout = QHBoxLayout()
            edit_btn = QPushButton("編輯")
            edit_btn.clicked.connect(
                lambda checked, mid=material.get("id"): self.on_edit_material(mid)
            )

            delete_btn = QPushButton("刪除")
            delete_btn.clicked.connect(
                lambda checked, mid=material.get("id"): self.on_delete_material(mid)
            )

            op_widget = QWidget()
            op_layout.addWidget(edit_btn)
            op_layout.addWidget(delete_btn)
            op_widget.setLayout(op_layout)
            self.material_table.setCellWidget(row, 3, op_widget)

        self.material_table.resizeColumnsToContents()

    def on_add_fluid(self):
        """添加流體"""
        dialog = AddLibraryDialog(self)
        dialog.type_combo.setCurrentText("流體")

        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self.storage.add_library_item(data)
            self.refresh_tables()
            QMessageBox.information(self, "成功", "流體已添加")

    def on_add_material(self):
        """添加材質"""
        dialog = AddLibraryDialog(self)
        dialog.type_combo.setCurrentText("材質")

        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self.storage.add_library_item(data)
            self.refresh_tables()
            QMessageBox.information(self, "成功", "材質已添加")

    def on_edit_fluid(self, fluid_id):
        """編輯流體"""
        fluid = self.storage.get_library_item(fluid_id)
        if not fluid:
            return

        dialog = AddLibraryDialog(self, fluid)

        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self.storage.update_library_item(fluid_id, data)
            self.refresh_tables()
            QMessageBox.information(self, "成功", "流體已更新")

    def on_edit_material(self, material_id):
        """編輯材質"""
        material = self.storage.get_library_item(material_id)
        if not material:
            return

        dialog = AddLibraryDialog(self, material)

        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self.storage.update_library_item(material_id, data)
            self.refresh_tables()
            QMessageBox.information(self, "成功", "材質已更新")

    def on_delete_fluid(self, fluid_id):
        """刪除流體"""
        reply = QMessageBox.question(
            self, "確認", "確定要刪除此流體嗎？", QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.storage.delete_library_item(fluid_id)
            self.refresh_tables()
            QMessageBox.information(self, "成功", "流體已刪除")

    def on_delete_material(self, material_id):
        """刪除材質"""
        reply = QMessageBox.question(
            self, "確認", "確定要刪除此材質嗎？", QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.storage.delete_library_item(material_id)
            self.refresh_tables()
            QMessageBox.information(self, "成功", "材質已刪除")
