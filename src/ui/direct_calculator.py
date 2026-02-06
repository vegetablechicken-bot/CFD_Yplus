# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
)
from PySide6.QtCore import Signal
from src.models.calculator import YPlusCalculator, YPlusResult


class DirectCalculatorTab(QWidget):
    """直接計算 y+ 的標籤頁"""

    result_calculated = Signal(YPlusResult)  # 結果計算信號

    def __init__(self):
        super().__init__()
        self.calculator = YPlusCalculator()
        self.last_result = None
        self.initUI()

    def initUI(self):
        """初始化 UI"""
        main_layout = QVBoxLayout()

        # 輸入參數組
        input_group = QGroupBox("計算參數")
        input_layout = QVBoxLayout()

        # u_τ 輸入
        u_tau_layout = QHBoxLayout()
        u_tau_layout.addWidget(QLabel("摩擦速度 u_τ:"))
        self.u_tau_input = QLineEdit()
        self.u_tau_input.setText("0.5")
        self.u_tau_input.setPlaceholderText("輸入摩擦速度 (m/s)")
        u_tau_layout.addWidget(self.u_tau_input)
        u_tau_layout.addWidget(QLabel("m/s"))
        input_layout.addLayout(u_tau_layout)

        # y 輸入
        y_layout = QHBoxLayout()
        y_layout.addWidget(QLabel("牆距離 y:"))
        self.y_input = QLineEdit()
        self.y_input.setText("1e-5")
        self.y_input.setPlaceholderText("輸入牆距離 (m)")
        y_layout.addWidget(self.y_input)
        y_layout.addWidget(QLabel("m"))
        input_layout.addLayout(y_layout)

        # ν 輸入
        nu_layout = QHBoxLayout()
        nu_layout.addWidget(QLabel("運動黏度 ν:"))
        self.nu_input = QLineEdit()
        self.nu_input.setText("1e-5")
        self.nu_input.setPlaceholderText("輸入運動黏度 (m²/s)")
        nu_layout.addWidget(self.nu_input)
        nu_layout.addWidget(QLabel("m²/s"))
        input_layout.addLayout(nu_layout)

        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)

        # 計算按鈕
        button_layout = QHBoxLayout()
        self.calculate_btn = QPushButton("計算 y+")
        self.calculate_btn.setMinimumHeight(40)
        self.calculate_btn.clicked.connect(self.on_calculate)
        button_layout.addWidget(self.calculate_btn)

        self.clear_btn = QPushButton("清除")
        self.clear_btn.clicked.connect(self.on_clear)
        button_layout.addWidget(self.clear_btn)

        main_layout.addLayout(button_layout)

        # 結果顯示區域
        result_group = QGroupBox("計算結果")
        result_layout = QVBoxLayout()

        self.result_display = QLineEdit()
        self.result_display.setReadOnly(True)
        self.result_display.setMinimumHeight(60)
        result_layout.addWidget(self.result_display)

        self.description_display = QLineEdit()
        self.description_display.setReadOnly(True)
        self.description_display.setMinimumHeight(80)
        result_layout.addWidget(self.description_display)

        self.solver_hint = QLineEdit()
        self.solver_hint.setReadOnly(True)
        self.solver_hint.setMinimumHeight(40)
        result_layout.addWidget(self.solver_hint)

        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group)

        # 常見預設值
        preset_group = QGroupBox("快速預設")
        preset_layout = QVBoxLayout()

        preset_button_layout = QHBoxLayout()

        self.preset_high_res_btn = QPushButton("高解析度 (y+=1)")
        self.preset_high_res_btn.clicked.connect(self.set_high_resolution)
        preset_button_layout.addWidget(self.preset_high_res_btn)

        self.preset_wall_func_btn = QPushButton("壁面函數 (y+=100)")
        self.preset_wall_func_btn.clicked.connect(self.set_wall_functions)
        preset_button_layout.addWidget(self.preset_wall_func_btn)

        preset_layout.addLayout(preset_button_layout)
        preset_group.setLayout(preset_layout)
        main_layout.addWidget(preset_group)

        main_layout.addStretch()
        self.setLayout(main_layout)

    def on_calculate(self):
        """計算 y+"""
        try:
            u_tau = float(self.u_tau_input.text())
            y = float(self.y_input.text())
            nu = float(self.nu_input.text())

            result = self.calculator.calculate_direct(u_tau, y, nu)
            self.last_result = result

            # 顯示結果
            self.result_display.setText(f"y+ = {result.y_plus:.6e}")
            self.description_display.setText(result.description)
            self.solver_hint.setText(f"推薦: {result.solver_method.value}")

            # 發送信號
            self.result_calculated.emit(result)

        except ValueError as e:
            self.result_display.setText(f"錯誤: {str(e)}")
            self.description_display.setText("")
            self.solver_hint.setText("")

    def on_clear(self):
        """清除設置"""
        self.u_tau_input.setText("0.5")
        self.y_input.setText("1e-5")
        self.nu_input.setText("1e-5")
        self.result_display.setText("")
        self.description_display.setText("")
        self.solver_hint.setText("")
        self.last_result = None

    def set_high_resolution(self):
        """設置高解析度預設"""
        # 設置 y+ = 1 的參數
        self.u_tau_input.setText("1.0")
        self.y_input.setText("1e-5")
        self.nu_input.setText("1e-5")
        self.on_calculate()

    def set_wall_functions(self):
        """設置壁面函數預設"""
        # 設置 y+ = 100 的參數
        self.u_tau_input.setText("1.0")
        self.y_input.setText("1e-3")
        self.nu_input.setText("1e-5")
        self.on_calculate()
