# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QComboBox,
    QLabel,
    QSpinBox,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQT as FigureCanvas
from matplotlib.figure import Figure
import numpy as np


class AdvancedVisualizationWidget(QWidget):
    """高級圖表可視化小部件 - 支援多種圖表類型"""

    def __init__(self, parent=None):
        super().__init__(parent)

        # 創建圖表
        self.figure = Figure(figsize=(12, 8), dpi=100)
        self.canvas = FigureCanvas(self.figure)

        # 創建控制面板
        control_layout = QHBoxLayout()

        control_layout.addWidget(QLabel("圖表類型:"))
        self.chart_type_combo = QComboBox()
        self.chart_type_combo.addItems(
            ["速度分布", "熱力圖", "等高線圖", "3D 表面圖", "網格結構", "速度梯度"]
        )
        self.chart_type_combo.currentTextChanged.connect(self.on_chart_type_changed)
        control_layout.addWidget(self.chart_type_combo)

        control_layout.addWidget(QLabel("色彩方案:"))
        self.colormap_combo = QComboBox()
        self.colormap_combo.addItems(
            ["viridis", "plasma", "inferno", "magma", "cool", "hot", "RdYlBu"]
        )
        control_layout.addWidget(self.colormap_combo)

        control_layout.addWidget(QLabel("DPI:"))
        self.dpi_spin = QSpinBox()
        self.dpi_spin.setMinimum(50)
        self.dpi_spin.setMaximum(200)
        self.dpi_spin.setValue(100)
        control_layout.addWidget(self.dpi_spin)

        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.on_refresh)
        control_layout.addWidget(self.refresh_btn)

        control_layout.addStretch()

        main_layout = QVBoxLayout()
        main_layout.addLayout(control_layout)
        main_layout.addWidget(self.canvas)
        self.setLayout(main_layout)

        # 存儲數據
        self.y_plus_data = None
        self.u_plus_data = None
        self.y_array = None
        self.u_tau = 1.0
        self.current_chart_type = "速度分布"

    def plot_velocity_profile(self, y_plus_max: float = 1000, u_tau: float = 1.0):
        """繪製速度分布圖"""
        from src.models.calculator import YPlusCalculator

        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # 生成數據
        y_plus_array = np.logspace(0, np.log10(y_plus_max), 100)
        y_plus_vals, u_plus_vals = (
            YPlusCalculator.calculate_boundary_layer_velocity_profile(
                y_plus_array, u_tau
            )
        )

        # 存儲數據供其他圖表使用
        self.y_plus_data = y_plus_vals
        self.u_plus_data = u_plus_vals
        self.u_tau = u_tau

        # 繪製主曲線
        ax.semilogx(y_plus_vals, u_plus_vals, "b-", linewidth=2.5, label="總速度分布")

        # 繪製子層和對數層
        ax.semilogx(
            y_plus_array,
            y_plus_array,
            "r--",
            alpha=0.6,
            linewidth=1.5,
            label="黏性底層",
        )

        kappa = 0.41
        C = 5.0
        log_layer = (1 / kappa) * np.log(y_plus_array) + C
        ax.semilogx(
            y_plus_array, log_layer, "g--", alpha=0.6, linewidth=1.5, label="對數層"
        )

        # 區域著色
        ax.axvspan(0.1, 5, alpha=0.15, color="red", label="黏性底層")
        ax.axvspan(5, 30, alpha=0.15, color="yellow", label="緩衝層")
        ax.axvspan(30, y_plus_max, alpha=0.15, color="green", label="對數層")

        ax.set_xlabel("y+ (無量綱牆距離)", fontsize=11, fontweight="bold")
        ax.set_ylabel("u+ (無量綱速度)", fontsize=11, fontweight="bold")
        ax.set_title("邊界層速度分布 (von Kármán 律)", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.4, which="both")
        ax.legend(loc="upper left", fontsize=10)

        self.canvas.draw()

    def plot_heatmap(self):
        """繪製熱力圖"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if self.y_plus_data is None:
            # 生成示例數據
            y = np.linspace(0, 0.01, 100)
            x = np.linspace(0, 1, 100)


            u_tau = self.u_tau
            nu = 1.5e-5

            y_plus = (u_tau * y) / nu
            y_plus = np.clip(y_plus, 0.1, 1000)

            # 計算速度分布
            data = np.zeros((len(y), len(x)))
            for i, yp in enumerate(y_plus):
                if yp < 5:
                    u_plus = yp
                elif yp < 30:
                    u_lam = yp
                    u_log = (1 / 0.41) * np.log(yp) + 5
                    weight = (yp - 5) / 25
                    u_plus = u_lam * (1 - weight) + u_log * weight
                else:
                    u_plus = (1 / 0.41) * np.log(yp) + 5

                data[i, :] = u_plus * (
                    1 + 0.3 * np.sin(np.linspace(0, 2 * np.pi, len(x)))
                )
        else:
            # 使用存儲的數據創建 2D 網格
            y_plus = self.y_plus_data
            x = np.linspace(0, 1, 100)
            data = np.outer(self.u_plus_data, np.ones_like(x))

        colormap = self.colormap_combo.currentText()
        im = ax.contourf(data, levels=20, cmap=colormap)

        cbar = self.figure.colorbar(im, ax=ax)
        cbar.set_label("無量綱速度 u+", fontsize=10, fontweight="bold")

        ax.set_xlabel("流向位置", fontsize=11, fontweight="bold")
        ax.set_ylabel("法向位置 (y+)", fontsize=11, fontweight="bold")
        ax.set_title("邊界層速度熱力分布圖", fontsize=13, fontweight="bold")

        self.canvas.draw()

    def plot_contour(self):
        """繪製等高線圖"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # 創建網格數據
        y = np.linspace(0, 0.01, 100)
        x = np.linspace(0, 1, 100)
        X, Y = np.meshgrid(x, y)


        u_tau = self.u_tau
        nu = 1.5e-5

        # 計算 y+ 分布
        Y_plus = (u_tau * Y) / nu
        Y_plus = np.clip(Y_plus, 0.1, 1000)

        # 計算速度
        U_plus = np.zeros_like(Y_plus)
        for i in range(len(y)):
            for j in range(len(x)):
                yp = Y_plus[i, j]
                if yp < 5:
                    U_plus[i, j] = yp
                elif yp < 30:
                    u_lam = yp
                    u_log = (1 / 0.41) * np.log(yp) + 5
                    weight = (yp - 5) / 25
                    U_plus[i, j] = u_lam * (1 - weight) + u_log * weight
                else:
                    U_plus[i, j] = (1 / 0.41) * np.log(yp) + 5

        colormap = self.colormap_combo.currentText()
        contour = ax.contour(X * 1000, Y_plus, U_plus, levels=15, cmap=colormap)
        ax.clabel(contour, inline=True, fontsize=8)

        contourf = ax.contourf(
            X * 1000, Y_plus, U_plus, levels=15, cmap=colormap, alpha=0.7
        )
        cbar = self.figure.colorbar(contourf, ax=ax)
        cbar.set_label("無量綱速度 u+", fontsize=10, fontweight="bold")

        ax.set_xlabel("流向位置 (mm)", fontsize=11, fontweight="bold")
        ax.set_ylabel("y+ (無量綱)", fontsize=11, fontweight="bold")
        ax.set_yscale("log")
        ax.set_title("邊界層速度等高線圖", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.3)

        self.canvas.draw()

    def plot_3d_surface(self):
        """繪製 3D 表面圖"""
        self.figure.clear()
        ax = self.figure.add_subplot(111, projection="3d")

        # 創建網格
        y = np.linspace(0, 0.01, 50)
        x = np.linspace(0, 1, 50)
        X, Y = np.meshgrid(x, y)


        u_tau = self.u_tau
        nu = 1.5e-5

        # 計算速度分布
        Y_plus = (u_tau * Y) / nu
        Y_plus = np.clip(Y_plus, 0.1, 1000)

        Z = np.zeros_like(Y_plus)
        for i in range(len(y)):
            for j in range(len(x)):
                yp = Y_plus[i, j]
                if yp < 5:
                    Z[i, j] = yp
                elif yp < 30:
                    u_lam = yp
                    u_log = (1 / 0.41) * np.log(yp) + 5
                    weight = (yp - 5) / 25
                    Z[i, j] = u_lam * (1 - weight) + u_log * weight
                else:
                    Z[i, j] = (1 / 0.41) * np.log(yp) + 5

        colormap = self.colormap_combo.currentText()
        surf = ax.plot_surface(
            X * 1000, Y_plus, Z, cmap=colormap, alpha=0.9, edgecolor="none"
        )

        cbar = self.figure.colorbar(surf, ax=ax, pad=0.1, shrink=0.8)
        cbar.set_label("u+", fontsize=10, fontweight="bold")

        ax.set_xlabel("X 位置 (mm)", fontsize=10, fontweight="bold")
        ax.set_ylabel("y+ (無量綱)", fontsize=10, fontweight="bold")
        ax.set_zlabel("u+ (無量綱速度)", fontsize=10, fontweight="bold")
        ax.set_yscale("log")
        ax.set_title("3D 邊界層速度分布", fontsize=12, fontweight="bold")

        self.canvas.draw()

    def plot_mesh_structure(self):
        """繪製網格結構"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)


        u_tau = self.u_tau
        nu = 1.5e-5

        # 按對數分佈生成網格
        target_y_plus_values = [0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500]

        y_values = []
        for yp in target_y_plus_values:
            y = (yp * nu) / u_tau
            y_values.append(y)

        # 繪製網格線
        x = np.array([0, 1])
        for i, y in enumerate(y_values):
            ax.plot(x, [y * 1000, y * 1000], "b-", linewidth=1.5, alpha=0.7)
            ax.text(1.05, y * 1000, f"y+={target_y_plus_values[i]:.1f}", fontsize=9)

        # 繪製邊界層邊界
        y_boundary = 0.01
        ax.plot(
            x,
            [y_boundary * 1000, y_boundary * 1000],
            "r-",
            linewidth=2.5,
            label="邊界層外邊界",
        )

        ax.set_xlim(-0.1, 1.5)
        ax.set_ylim(0, y_boundary * 1000 + 1)
        ax.set_xlabel("流向位置", fontsize=11, fontweight="bold")
        ax.set_ylabel("距壁面距離 (mm)", fontsize=11, fontweight="bold")
        ax.set_title("邊界層網格結構（逆向取對數）", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.3, axis="y")
        ax.legend(fontsize=10)
        ax.set_aspect("auto")

        self.canvas.draw()

    def plot_velocity_gradient(self):
        """繪製速度梯度"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if self.y_plus_data is None:
            from src.models.calculator import YPlusCalculator

            y_plus_max = 1000
            y_plus_array = np.logspace(0, np.log10(y_plus_max), 200)
            _, u_plus_vals = YPlusCalculator.calculate_boundary_layer_velocity_profile(
                y_plus_array, self.u_tau
            )
        else:
            y_plus_array = self.y_plus_data
            u_plus_vals = self.u_plus_data

        # 計算梯度 du+/dy+
        dudyp = np.gradient(u_plus_vals, y_plus_array)

        # 繪製
        ax.loglog(y_plus_array, dudyp, "b-", linewidth=2.5, label="du+/dy+")

        # 理論值
        # 黏性底層：du+/dy+ = 1
        # 對數層：du+/dy+ = 1/(κ*y+)
        kappa = 0.41
        theoretical_log = 1 / (kappa * y_plus_array)

        ax.loglog(
            y_plus_array,
            theoretical_log,
            "r--",
            linewidth=2,
            alpha=0.7,
            label="對數層理論值",
        )
        ax.axhline(
            y=1,
            color="g",
            linestyle="--",
            linewidth=2,
            alpha=0.7,
            label="黏性底層理論值",
        )

        ax.set_xlabel("y+ (無量綱牆距)", fontsize=11, fontweight="bold")
        ax.set_ylabel("du+/dy+ (速度梯度)", fontsize=11, fontweight="bold")
        ax.set_title("邊界層速度梯度分布", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.4, which="both")
        ax.legend(fontsize=10)

        self.canvas.draw()

    def on_chart_type_changed(self, chart_type: str):
        """圖表類型變更"""
        self.current_chart_type = chart_type
        self.on_refresh()

    def on_refresh(self):
        """刷新圖表"""
        if self.current_chart_type == "速度分布":
            self.plot_velocity_profile()
        elif self.current_chart_type == "熱力圖":
            self.plot_heatmap()
        elif self.current_chart_type == "等高線圖":
            self.plot_contour()
        elif self.current_chart_type == "3D 表面圖":
            self.plot_3d_surface()
        elif self.current_chart_type == "網格結構":
            self.plot_mesh_structure()
        elif self.current_chart_type == "速度梯度":
            self.plot_velocity_gradient()

    def update_visualization(self, y_plus_max: float = 1000, u_tau: float = 1.0):
        """更新可視化數據"""
        self.u_tau = u_tau
        self.plot_velocity_profile(y_plus_max, u_tau)
        self.on_refresh()
