# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
    QComboBox,
    QDoubleSpinBox,
)
from PySide6.QtCore import Signal
from src.models.calculator import YPlusCalculator, YPlusResult


class FluidCalculatorTab(QWidget):
    """從流體特性計算 y+ 的標籤頁"""

    result_calculated = Signal(YPlusResult)

    def __init__(self):
        super().__init__()
        self.calculator = YPlusCalculator()
        self.last_result = None
        self.initUI()

    def initUI(self):
        """初始化 UI"""
        main_layout = QVBoxLayout()

        # 流體選擇組
        fluid_group = QGroupBox("流體特性")
        fluid_layout = QVBoxLayout()

        # 流體選擇
        fluid_select_layout = QHBoxLayout()
        fluid_select_layout.addWidget(QLabel("選擇流體:"))
        self.fluid_combo = QComboBox()
        self.fluid_combo.addItems(self.calculator.get_available_fluids())
        self.fluid_combo.currentTextChanged.connect(self.on_fluid_changed)
        self.fluid_combo.setCurrentText("空氣")
        fluid_select_layout.addWidget(self.fluid_combo)
        fluid_layout.addLayout(fluid_select_layout)

        # 密度
        density_layout = QHBoxLayout()
        density_layout.addWidget(QLabel("密度 ρ:"))
        self.density_input = QDoubleSpinBox()
        self.density_input.setMinimum(0)
        self.density_input.setMaximum(10000)
        self.density_input.setValue(1.204)
        self.density_input.setSuffix(" kg/m³")
        self.density_input.setDecimals(4)
        density_layout.addWidget(self.density_input)
        fluid_layout.addLayout(density_layout)

        # 動力黏度
        mu_layout = QHBoxLayout()
        mu_layout.addWidget(QLabel("動力黏度 μ:"))
        self.mu_input = QLineEdit()
        self.mu_input.setText("1.81e-5")
        self.mu_input.setPlaceholderText("Pa·s")
        mu_layout.addWidget(self.mu_input)
        mu_layout.addWidget(QLabel("Pa·s"))
        fluid_layout.addLayout(mu_layout)

        # 運動黏度（唯讀，自動計算）
        nu_layout = QHBoxLayout()
        nu_layout.addWidget(QLabel("運動黏度 ν:"))
        self.nu_display = QLineEdit()
        self.nu_display.setReadOnly(True)
        self.nu_display.setText("1.505e-05")
        nu_layout.addWidget(self.nu_display)
        nu_layout.addWidget(QLabel("m²/s"))
        fluid_layout.addLayout(nu_layout)

        fluid_group.setLayout(fluid_layout)
        main_layout.addWidget(fluid_group)

        # 流動條件組
        flow_group = QGroupBox("流動條件")
        flow_layout = QVBoxLayout()

        # 流速
        velocity_layout = QHBoxLayout()
        velocity_layout.addWidget(QLabel("流速 V:"))
        self.velocity_input = QDoubleSpinBox()
        self.velocity_input.setMinimum(0)
        self.velocity_input.setMaximum(1000)
        self.velocity_input.setValue(10.0)
        self.velocity_input.setSuffix(" m/s")
        self.velocity_input.setDecimals(2)
        velocity_layout.addWidget(self.velocity_input)
        flow_layout.addLayout(velocity_layout)

        # 特徵長度
        char_length_layout = QHBoxLayout()
        char_length_layout.addWidget(QLabel("特徵長度 D (直徑/弦長):"))
        self.char_length_input = QDoubleSpinBox()
        self.char_length_input.setMinimum(0.001)
        self.char_length_input.setMaximum(1000)
        self.char_length_input.setValue(0.1)
        self.char_length_input.setSuffix(" m")
        self.char_length_input.setDecimals(4)
        char_length_layout.addWidget(self.char_length_input)
        flow_layout.addLayout(char_length_layout)

        # 雷諾數（唯讀，自動計算）
        reynolds_layout = QHBoxLayout()
        reynolds_layout.addWidget(QLabel("雷諾數 Re:"))
        self.reynolds_display = QLineEdit()
        self.reynolds_display.setReadOnly(True)
        reynolds_layout.addWidget(self.reynolds_display)
        flow_layout.addLayout(reynolds_layout)

        # 牆距離
        wall_y_layout = QHBoxLayout()
        wall_y_layout.addWidget(QLabel("牆距離 y:"))
        self.wall_y_input = QLineEdit()
        self.wall_y_input.setText("1e-5")
        self.wall_y_input.setPlaceholderText("m")
        wall_y_layout.addWidget(self.wall_y_input)
        wall_y_layout.addWidget(QLabel("m"))
        flow_layout.addLayout(wall_y_layout)

        flow_group.setLayout(flow_layout)
        main_layout.addWidget(flow_group)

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

        self.u_tau_display = QLineEdit()
        self.u_tau_display.setReadOnly(True)
        self.u_tau_display.setMinimumHeight(40)
        result_layout.addWidget(self.u_tau_display)

        self.solver_hint = QLineEdit()
        self.solver_hint.setReadOnly(True)
        self.solver_hint.setMinimumHeight(40)
        result_layout.addWidget(self.solver_hint)

        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group)

        main_layout.addStretch()
        self.setLayout(main_layout)

    def on_fluid_changed(self):
        """流體變更時更新密度和黏度"""
        fluid_name = self.fluid_combo.currentText()
        props = self.calculator.get_fluid_properties(fluid_name)

        if props:
            self.density_input.setValue(props.density)
            self.mu_input.setText(f"{props.dynamic_viscosity:.6e}")
            self.nu_display.setText(f"{props.kinematic_viscosity:.6e}")

    def on_calculate(self):
        """計算 y+"""
        try:
            velocity = self.velocity_input.value()
            char_length = self.char_length_input.value()
            density = self.density_input.value()

            mu_text = self.mu_input.text()
            nu_text = self.nu_display.text()
            wall_y = float(self.wall_y_input.text())

            mu = float(mu_text)
            nu = float(nu_text)

            # 計算雷諾數
            reynolds = (velocity * char_length) / nu
            self.reynolds_display.setText(f"{reynolds:.2e}")

            # 從雷諾數計算 y+
            result = self.calculator.calculate_from_reynolds(
                velocity=velocity,
                characteristic_length=char_length,
                fluid="custom",
                wall_y=wall_y,
                rho=density,
                mu=mu,
                nu=nu,
            )

            self.last_result = result

            # 顯示結果
            self.result_display.setText(f"y+ = {result.y_plus:.6e}")
            self.u_tau_display.setText(f"摩擦速度 u_τ = {result.u_tau:.6e} m/s")
            self.solver_hint.setText(f"推薦: {result.solver_method.value}")

            # 發送信號
            self.result_calculated.emit(result)

        except ValueError as e:
            self.result_display.setText(f"錯誤: {str(e)}")
            self.u_tau_display.setText("")
            self.solver_hint.setText("")

    def on_clear(self):
        """清除設置"""
        self.fluid_combo.setCurrentText("空氣")
        self.velocity_input.setValue(10.0)
        self.char_length_input.setValue(0.1)
        self.wall_y_input.setText("1e-5")
        self.result_display.setText("")
        self.u_tau_display.setText("")
        self.solver_hint.setText("")
        self.reynolds_display.setText("")
        self.last_result = None
