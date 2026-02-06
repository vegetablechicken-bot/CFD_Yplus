# -*- coding: utf-8 -*-
import sys
import json
from pathlib import Path

# 添加項目根目錄到 Python 路徑
sys.path.insert(0, str(Path(__file__).parent.parent))

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFileDialog,
    QGroupBox,
    QSpinBox,
)
from src.ui.direct_calculator import DirectCalculatorTab
from src.ui.fluid_calculator import FluidCalculatorTab
from src.ui.history_tab import HistoryTab
from src.ui.library_tab import LibraryTab
from src.ui.advanced_visualization import AdvancedVisualizationWidget
from src.utils.storage import StorageManager
from src.utils.theme import ThemeManager


class MainWindow(QMainWindow):
    """主應用程序窗口"""

    def __init__(self):
        super().__init__()
        self.storage = StorageManager()
        self.current_theme = "亮色"
        self.initUI()
        self.setWindowTitle("CFD y+ 計算器 v1.0.1 - 高級可視化版")
        self.setGeometry(50, 50, 1400, 900)

    def initUI(self):
        """初始化主 UI"""
        # 創建中心部件
        central_widget = QWidget()
        main_layout = QVBoxLayout()

        # 創建標籤頁
        self.tab_widget = QTabWidget()

        # 1. 直接計算標籤
        self.direct_tab = DirectCalculatorTab()
        self.direct_tab.result_calculated.connect(self.on_direct_result)
        self.tab_widget.addTab(self.direct_tab, "直接計算")

        # 2. 流體特性計算標籤
        self.fluid_tab = FluidCalculatorTab()
        self.fluid_tab.result_calculated.connect(self.on_fluid_result)
        self.tab_widget.addTab(self.fluid_tab, "流體特性計算")

        # 3. 邊界層可視化標籤
        self.visualization_tab = QWidget()
        viz_layout = QVBoxLayout()

        control_group = QGroupBox("邊界層參數")
        control_layout = QHBoxLayout()

        control_layout.addWidget(QLabel("摩擦速度 u_τ (m/s):"))
        self.viz_u_tau_input = QLineEdit()
        self.viz_u_tau_input.setText("1.0")
        control_layout.addWidget(self.viz_u_tau_input)

        control_layout.addWidget(QLabel("y+ 最大值:"))
        self.viz_y_plus_max_input = QSpinBox()
        self.viz_y_plus_max_input.setMinimum(10)
        self.viz_y_plus_max_input.setMaximum(10000)
        self.viz_y_plus_max_input.setValue(1000)
        control_layout.addWidget(self.viz_y_plus_max_input)

        plot_btn = QPushButton("繪製")
        plot_btn.clicked.connect(self.on_plot_velocity)
        control_layout.addWidget(plot_btn)

        control_group.setLayout(control_layout)
        viz_layout.addWidget(control_group)

        self.viz_widget = AdvancedVisualizationWidget()
        viz_layout.addWidget(self.viz_widget)

        self.visualization_tab.setLayout(viz_layout)
        self.tab_widget.addTab(self.visualization_tab, "高級可視化")

        # 4. 歷史記錄標籤
        self.history_tab = HistoryTab()
        self.tab_widget.addTab(self.history_tab, "歷史記錄")

        # 5. 參數庫標籤
        self.library_tab = LibraryTab()
        self.tab_widget.addTab(self.library_tab, "參數庫")

        # 6. 幫助標籤
        self.help_tab = QWidget()
        help_layout = QVBoxLayout()

        help_text = QLineEdit()
        help_text.setReadOnly(True)
        help_content = """CFD y+ 計算器 - 使用說明

【標籤頁功能】
1. 直接計算：輸入摩擦速度、牆距離、運動黏度，直接計算 y+
   - 公式: y+ = (u_τ × y) / ν
   - 包含快速預設按鈕

2. 流體特性計算：輸入流速、特徵長度和流體選擇，自動計算雷諾數和 y+
   - 自動選擇流體參數或手動輸入
   - 計算摩擦速度和相關無量綱數

3. 邊界層可視化：展示邊界層速度分布曲線 (von Kármán 律)
   - 黏性底層 (y+ < 5)
   - 緩衝層 (5 ≤ y+ ≤ 30)
   - 對數層 (y+ > 30)

4. 歷史記錄：管理所有計算記錄
   - 對比多個工況
   - 導出為 CSV
   - 刪除或清除全部

5. 參數庫：管理流體和材質參數
   - 添加、編輯、刪除自定義流體/材質
   - 快速調用參數

【求解方法建議】
- y+ < 1: 壁面貼體求解 (精度最高，計算量最大)
- 1 ≤ y+ ≤ 5: 高網格密度求解 (推薦用於工程應用)
- 5 < y+ ≤ 30: 光滑壁面估計
- 30 < y+ < 300: 壁面函數方法 (計算效率高)
- y+ > 300: 粗網格壁面處理

【常見應用】
- 翼型繞流: Re ~ 10^6, 推薦 y+ = 1
- 圓柱繞流: Re ~ 10^4-10^5, 推薦 y+ = 1-10
- 管流: 光滑管推薦 y+ ~ 1
- 機械設備冷卻: y+ = 30-300 (壁面函數)

【單位說明】
- 速度: m/s
- 距離/長度: m
- 密度: kg/m³
- 動力黏度: Pa·s
- 運動黏度: m²/s
"""
        help_text.setText(help_content)
        help_layout.addWidget(help_text)
        self.help_tab.setLayout(help_layout)
        self.tab_widget.addTab(self.help_tab, "幫助")

        main_layout.addWidget(self.tab_widget)

        # 底部狀態欄
        status_layout = QHBoxLayout()
        status_layout.addWidget(QLabel("版本: 1.0.0"))
        status_layout.addStretch()
        self.status_label = QLabel("就緒")
        status_layout.addWidget(self.status_label)

        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # 創建功能表
        self.create_menu()

    def create_menu(self):
        """創建菜單欄"""
        menubar = self.menuBar()

        # 文件菜單
        file_menu = menubar.addMenu("文件 (&F)")

        import_action = file_menu.addAction("導入 CFD 計算結果 (&I)")
        import_action.triggered.connect(self.on_import_cfd)

        export_action = file_menu.addAction("導出設置 (&E)")
        export_action.triggered.connect(self.on_export_settings)

        file_menu.addSeparator()

        exit_action = file_menu.addAction("退出 (&Q)")
        exit_action.triggered.connect(self.close)

        # 視圖菜單
        view_menu = menubar.addMenu("視圖 (&V)")

        theme_submenu = view_menu.addMenu("主題 (&T)")
        for theme in ThemeManager.get_available_themes():
            action = theme_submenu.addAction(theme)
            action.triggered.connect(lambda checked, t=theme: self.on_theme_changed(t))

        view_menu.addSeparator()

        fullscreen_action = view_menu.addAction("全屏 (&F)")
        fullscreen_action.triggered.connect(self.toggle_fullscreen)

        # 工具菜單
        tool_menu = menubar.addMenu("工具 (&T)")

        clear_history_action = tool_menu.addAction("清除歷史記錄")
        clear_history_action.triggered.connect(self.on_clear_history)

        reset_library_action = tool_menu.addAction("重置參數庫")
        reset_library_action.triggered.connect(self.on_reset_library)

        # 幫助菜單
        help_menu = menubar.addMenu("幫助 (&H)")

        about_action = help_menu.addAction("關於 (&A)")
        about_action.triggered.connect(self.on_about)

        keyboard_action = help_menu.addAction("快捷鍵 (&K)")
        keyboard_action.triggered.connect(self.on_keyboard_help)

        # 應用初始主題
        ThemeManager.apply_theme(QApplication.instance(), self.current_theme)

    def on_direct_result(self, result):
        """直接計算結果回調"""
        record = {
            "case_name": f"直接計算_y+={result.y_plus:.2e}",
            "y_plus": result.y_plus,
            "u_tau": result.u_tau,
            "method": "direct",
            "solver_method": result.solver_method.value,
            "y": result.y,
            "nu": result.nu,
        }
        self.history_tab.add_calculation_record(record)
        self.status_label.setText(f"計算完成: y+ = {result.y_plus:.6e}")

    def on_fluid_result(self, result):
        """流體計算結果回調"""
        record = {
            "case_name": f"流體計算_y+={result.y_plus:.2e}",
            "y_plus": result.y_plus,
            "u_tau": result.u_tau,
            "method": "fluid",
            "solver_method": result.solver_method.value,
            "y": result.y,
            "nu": result.nu,
        }
        self.history_tab.add_calculation_record(record)
        self.status_label.setText(f"計算完成: y+ = {result.y_plus:.6e}")

    def on_plot_velocity(self):
        """繪製速度分布"""
        try:
            u_tau = float(self.viz_u_tau_input.text())
            y_plus_max = self.viz_y_plus_max_input.value()

            self.viz_widget.update_visualization(y_plus_max, u_tau)
            self.status_label.setText(
                f"邊界層速度分布已繪製 (u_τ={u_tau:.4f} m/s, y+ 範圍=0-{y_plus_max})"
            )
        except ValueError:
            QMessageBox.warning(self, "錯誤", "請輸入有效的參數")

    def on_import_cfd(self):
        """導入 CFD 計算結果"""
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "導入 CFD 計算結果",
            "",
            "JSON Files (*.json);;CSV Files (*.csv);;All Files (*)",
        )

        if filepath:
            try:
                if filepath.endswith(".json"):
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if isinstance(data, dict):
                            self.storage.add_history_record(data)
                            self.history_tab.refresh_table()
                            QMessageBox.information(self, "成功", "CFD 結果已導入")
                        else:
                            QMessageBox.warning(self, "錯誤", "JSON 格式無效")
                else:
                    QMessageBox.warning(self, "提示", "目前只支持 JSON 格式導入")
            except Exception as e:
                QMessageBox.warning(self, "錯誤", f"導入失敗: {str(e)}")

    def on_export_settings(self):
        """導出設置"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "導出設置", "", "JSON Files (*.json)"
        )

        if filepath:
            try:
                settings = {
                    "library": self.storage._load_json(self.storage.library_file),
                    "history": self.storage._load_json(self.storage.history_file),
                }

                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(settings, f, ensure_ascii=False, indent=2)

                QMessageBox.information(self, "成功", f"設置已導出到 {filepath}")
            except Exception as e:
                QMessageBox.warning(self, "錯誤", f"導出失敗: {str(e)}")

    def on_clear_history(self):
        """清除歷史記錄"""
        reply = QMessageBox.question(
            self, "確認", "確定要清除所有歷史記錄嗎？", QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.storage.clear_history()
            self.history_tab.refresh_table()
            QMessageBox.information(self, "成功", "歷史記錄已清除")

    def on_reset_library(self):
        """重置參數庫"""
        reply = QMessageBox.question(
            self,
            "確認",
            "確定要重置參數庫嗎？所有自定義項目將被刪除。",
            QMessageBox.Yes | QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            # 重新創建預設參數庫
            default_library = self.storage._create_default_library()
            self.storage._save_json(self.storage.library_file, default_library)
            self.library_tab.refresh_tables()
            QMessageBox.information(self, "成功", "參數庫已重置")

    def on_about(self):
        """關於對話框"""
        about_text = """CFD y+ 計算器 v1.0

功能：
- 直接計算邊界層無量綱參數 y+
- 從流體特性和流動條件計算 y+
- 邊界層速度分布可視化
- 多工況對比和分析
- 參數庫管理
- 計算歷史記錄

【應用領域】
CFD（計算流體動力學）的網格獨立性研究
邊界層分析和網格策略優化
壁面函數選擇和邊界條件設置

【聯絡資訊】
基於 PySide6 和 NumPy/Matplotlib
開源應用，歡迎反饋和改進

【主要功能】
✓ 雙模式計算
✓ 多標籤頁設計
✓ 歷史記錄與對比
✓ 邊界層可視化
✓ 參數庫管理
✓ 數據導入/導出
✓ CFD 結果整合"""

        QMessageBox.information(self, "關於", about_text)

    def on_theme_changed(self, theme_name: str):
        """切換主題"""
        self.current_theme = theme_name
        ThemeManager.apply_theme(QApplication.instance(), theme_name)
        QMessageBox.information(self, "成功", f"已切換到 {theme_name} 主題")

    def toggle_fullscreen(self):
        """切換全屏"""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def on_keyboard_help(self):
        """鍵盤快捷鍵幫助"""
        help_text = """【快捷鍵】

文件菜單：
  Ctrl+I  - 導入 CFD 結果
  Ctrl+E  - 導出設置
  Alt+F4  - 退出應用

視圖菜單：
  F11     - 全屏/退出全屏
  
標籤頁切換：
  Ctrl+1  - 直接計算
  Ctrl+2  - 流體特性計算
  Ctrl+3  - 高級可視化
  Ctrl+4  - 歷史記錄
  Ctrl+5  - 參數庫
  Ctrl+6  - 幫助

計算標籤：
  Enter   - 執行計算
  Ctrl+R  - 清除設置

圖表可視化：
  Ctrl+S  - 保存圖表
  Ctrl+R  - 刷新圖表"""

        QMessageBox.information(self, "快捷鍵", help_text)


def main():
    """應用程序主函數"""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
