# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QFileDialog,
    QMessageBox,
    QGroupBox,
)
from src.utils.storage import StorageManager
from src.ui.visualization import VisualizationWidget
from datetime import datetime


class HistoryTab(QWidget):
    """歷史記錄與工況對比標籤頁"""

    def __init__(self):
        super().__init__()
        self.storage = StorageManager()
        self.selected_records = []
        self.initUI()
        self.refresh_table()

    def initUI(self):
        """初始化 UI"""
        main_layout = QVBoxLayout()

        # 歷史記錄表格
        table_group = QGroupBox("計算歷史記錄")
        table_layout = QVBoxLayout()

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels(
            ["工況名稱", "y+ 值", "u_τ (m/s)", "Re", "時間", "求解建議", "刪除"]
        )
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setSelectionMode(QTableWidget.MultiSelection)
        self.history_table.setMinimumHeight(200)

        table_layout.addWidget(self.history_table)
        table_group.setLayout(table_layout)
        main_layout.addWidget(table_group)

        # 操作按鈕
        button_group = QGroupBox("操作")
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.refresh_table)
        button_layout.addWidget(self.refresh_btn)

        self.compare_btn = QPushButton("對比選中工況")
        self.compare_btn.clicked.connect(self.on_compare)
        button_layout.addWidget(self.compare_btn)

        self.export_btn = QPushButton("導出為 CSV")
        self.export_btn.clicked.connect(self.on_export)
        button_layout.addWidget(self.export_btn)

        self.clear_all_btn = QPushButton("清除全部")
        self.clear_all_btn.clicked.connect(self.on_clear_all)
        button_layout.addWidget(self.clear_all_btn)

        button_group.setLayout(button_layout)
        main_layout.addWidget(button_group)

        # 圖表顯示區域
        chart_group = QGroupBox("對比圖表")
        chart_layout = QVBoxLayout()

        self.visualization_widget = VisualizationWidget()
        chart_layout.addWidget(self.visualization_widget)

        chart_group.setLayout(chart_layout)
        main_layout.addWidget(chart_group)

        self.setLayout(main_layout)

    def refresh_table(self):
        """刷新歷史記錄表格"""
        records = self.storage.get_history_records()

        self.history_table.setRowCount(len(records))

        for row, record in enumerate(records):
            # 工況名稱
            name_item = QTableWidgetItem(record.get("case_name", f"工況{row + 1}"))
            self.history_table.setItem(row, 0, name_item)

            # y+ 值
            y_plus = record.get("y_plus", 0)
            y_plus_item = QTableWidgetItem(f"{y_plus:.6e}")
            self.history_table.setItem(row, 1, y_plus_item)

            # u_τ 值
            u_tau = record.get("u_tau", 0)
            u_tau_item = QTableWidgetItem(f"{u_tau:.6e}")
            self.history_table.setItem(row, 2, u_tau_item)

            # Re 值
            reynolds = record.get("reynolds", "")
            re_item = QTableWidgetItem(str(reynolds))
            self.history_table.setItem(row, 3, re_item)

            # 時間
            timestamp = record.get("timestamp", "")
            if timestamp:
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            else:
                time_str = ""
            time_item = QTableWidgetItem(time_str)
            self.history_table.setItem(row, 4, time_item)

            # 求解建議
            solver = record.get("solver_method", "")
            solver_item = QTableWidgetItem(solver)
            self.history_table.setItem(row, 5, solver_item)

            # 刪除按鈕
            delete_btn = QPushButton("刪除")
            delete_btn.clicked.connect(
                lambda checked, r=row, rec_id=record.get("id"): self.on_delete_record(
                    rec_id
                )
            )
            self.history_table.setCellWidget(row, 6, delete_btn)

        # 調整列寬
        self.history_table.resizeColumnsToContents()

    def on_delete_record(self, record_id):
        """刪除單筆記錄"""
        if self.storage.delete_history_record(record_id):
            self.refresh_table()
            QMessageBox.information(self, "成功", "記錄已刪除")
        else:
            QMessageBox.warning(self, "失敗", "刪除記錄失敗")

    def on_compare(self):
        """對比選中的工況"""
        selected_rows = [
            index.row() for index in self.history_table.selectionModel().selectedRows()
        ]

        if len(selected_rows) < 2:
            QMessageBox.warning(self, "警告", "請選擇至少 2 個工況進行對比")
            return

        records = self.storage.get_history_records()
        comparison_cases = []

        for row in selected_rows:
            if row < len(records):
                record = records[row]
                comparison_cases.append(
                    {
                        "name": record.get("case_name", f"工況{row + 1}"),
                        "y_plus": record.get("y_plus", 0),
                    }
                )

        # 繪製對比圖表
        self.visualization_widget.plot_yplus_values(comparison_cases)

        QMessageBox.information(self, "成功", f"已對比 {len(comparison_cases)} 個工況")

    def on_export(self):
        """導出為 CSV"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "導出歷史記錄", "", "CSV Files (*.csv)"
        )

        if filepath:
            try:
                self.storage.export_history_to_csv(filepath)
                QMessageBox.information(self, "成功", f"已導出到 {filepath}")
            except Exception as e:
                QMessageBox.warning(self, "錯誤", f"導出失敗: {str(e)}")

    def on_clear_all(self):
        """清除所有歷史記錄"""
        reply = QMessageBox.question(
            self, "確認", "確定要清除所有歷史記錄嗎？", QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.storage.clear_history()
            self.refresh_table()
            QMessageBox.information(self, "成功", "已清除所有歷史記錄")

    def add_calculation_record(self, result_dict: dict):
        """添加計算記錄"""
        self.storage.add_history_record(result_dict)
        self.refresh_table()
