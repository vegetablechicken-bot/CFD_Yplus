# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQT as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
from typing import List, Dict


class VisualizationWidget(QWidget):
    """圖表可視化小部件"""

    def __init__(self, parent=None):
        super().__init__(parent)

        # 創建圖表
        self.figure = Figure(figsize=(10, 6), dpi=100)
        self.canvas = FigureCanvas(self.figure)

        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def plot_velocity_profile(self, y_plus_max: float = 1000, u_tau: float = 1.0):
        """繪製邊界層速度分布"""
        from src.models.calculator import YPlusCalculator

        # 清除之前的圖表
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # 生成 y+ 數組 (對數尺度)
        y_plus_array = np.logspace(0, np.log10(y_plus_max), 100)

        # 計算速度分布
        y_plus_vals, u_plus_vals = (
            YPlusCalculator.calculate_boundary_layer_velocity_profile(
                y_plus_array, u_tau
            )
        )

        # 繪製
        ax.semilogx(y_plus_vals, u_plus_vals, "b-", linewidth=2, label="總速度分布")

        # 添加參考線
        ax.semilogx(
            y_plus_array, y_plus_array, "r--", alpha=0.5, label="黏性底層 (u+=y+)"
        )

        kappa = 0.41
        C = 5.0
        log_layer = (1 / kappa) * np.log(y_plus_array) + C
        ax.semilogx(y_plus_array, log_layer, "g--", alpha=0.5, label="對數層")

        # 標記區域
        ax.axvspan(0.1, 5, alpha=0.1, color="red", label="黏性底層")
        ax.axvspan(5, 30, alpha=0.1, color="yellow", label="緩衝層")
        ax.axvspan(30, y_plus_max, alpha=0.1, color="green", label="對數層")

        ax.set_xlabel("y+ (無量綱牆距離)")
        ax.set_ylabel("u+ (無量綱速度)")
        ax.set_title("邊界層速度分布 (von Kármán 速度分布)")
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper left")

        self.canvas.draw()

    def plot_yplus_values(self, cases: List[Dict[str, any]]):
        """繪製多工況 y+ 對比圖"""
        # 清除之前的圖表
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        case_names = [case.get("name", f"Case {i}") for i, case in enumerate(cases)]
        y_plus_values = [case.get("y_plus", 0) for case in cases]
        colors = [
            "red"
            if yp < 1
            else "orange"
            if yp <= 5
            else "yellow"
            if yp <= 30
            else "green"
            for yp in y_plus_values
        ]

        bars = ax.bar(
            case_names, y_plus_values, color=colors, edgecolor="black", linewidth=1.5
        )

        # 添加參考線
        ax.axhline(y=1, color="red", linestyle="--", alpha=0.5, label="y+=1")
        ax.axhline(y=5, color="orange", linestyle="--", alpha=0.5, label="y+=5")
        ax.axhline(y=30, color="yellow", linestyle="--", alpha=0.5, label="y+=30")
        ax.axhline(y=300, color="green", linestyle="--", alpha=0.5, label="y+=300")

        # 在柱上顯示數值
        for bar, val in zip(bars, y_plus_values):
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                height,
                f"{val:.2e}",
                ha="center",
                va="bottom",
                fontsize=9,
            )

        ax.set_ylabel("y+ 值")
        ax.set_title("多工況 y+ 對比")
        ax.set_yscale("log")
        ax.grid(True, alpha=0.3, axis="y")
        ax.legend()

        self.canvas.draw()

    def plot_first_grid_height(
        self, u_tau_values: List[float], y_plus_target: float = 1.0
    ):
        """繪製不同摩擦速度下的第一層網格高度"""
        from src.models.calculator import YPlusCalculator

        # 清除之前的圖表
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        nu = 1.5e-5  # 標準空氣
        grid_heights = []

        for u_tau in u_tau_values:
            if u_tau > 0:
                height = YPlusCalculator.estimate_first_grid_height(
                    y_plus_target, u_tau, nu
                )
                grid_heights.append(height)
            else:
                grid_heights.append(0)

        ax.plot(u_tau_values, grid_heights, "bo-", linewidth=2, markersize=6)

        ax.set_xlabel("摩擦速度 u_τ (m/s)")
        ax.set_ylabel("第一層網格高度 (m)")
        ax.set_title(f"第一層網格高度 (目標 y+ = {y_plus_target})")
        ax.grid(True, alpha=0.3)
        ax.set_yscale("log")

        self.canvas.draw()

    def plot_y_plus_vs_distance(self, u_tau: float, nu: float, y_max: float = 0.01):
        """繪製 y+ 隨距離變化"""
        # 清除之前的圖表
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # 生成距離陣列
        y_array = np.logspace(-6, np.log10(y_max), 100)

        # 計算 y+
        y_plus_array = (u_tau * y_array) / nu

        ax.loglog(y_array * 1000, y_plus_array, "b-", linewidth=2)  # 轉換為 mm

        # 添加參考線
        ax.axhline(y=1, color="red", linestyle="--", alpha=0.5, label="y+=1")
        ax.axhline(y=5, color="orange", linestyle="--", alpha=0.5, label="y+=5")
        ax.axhline(y=30, color="yellow", linestyle="--", alpha=0.5, label="y+=30")
        ax.axhline(y=300, color="green", linestyle="--", alpha=0.5, label="y+=300")

        ax.set_xlabel("牆距離 (mm)")
        ax.set_ylabel("y+")
        ax.set_title(f"y+ 隨距離變化 (u_τ={u_tau} m/s, ν={nu:.2e} m²/s)")
        ax.grid(True, alpha=0.3, which="both")
        ax.legend()

        self.canvas.draw()
