# -*- coding: utf-8 -*-
import math
import numpy as np
from typing import Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class SolverMethod(Enum):
    """求解方法建議"""

    WALL_RESOLVED = "壁面貼體 (y+ < 1)"
    HIGH_RESOLUTION = "高網格密度 (1 ≤ y+ ≤ 5)"
    WALL_FUNCTIONS = "壁面函數 (30 < y+ < 300)"
    SMOOTH_WALL = "光滑壁面估計 (y+ ≈ 1-10)"


@dataclass
class YPlusResult:
    """y+ 計算結果"""

    y_plus: float
    u_tau: float
    y: float
    nu: float
    solver_method: SolverMethod
    description: str

    def __str__(self) -> str:
        return f"y+ = {self.y_plus:.6e}\n求解方法: {self.solver_method.value}"


@dataclass
class FluidProperties:
    """流體特性"""

    name: str
    density: float  # kg/m^3
    dynamic_viscosity: float  # Pa·s
    kinematic_viscosity: float  # m^2/s
    temperature: float = 20.0  # 攝氏度
    pressure: float = 101325  # Pa


class YPlusCalculator:
    """CFD y+ 計算器"""

    # 預設流體特性（在 20°C 的標準條件下）
    FLUID_DATABASE = {
        "空氣": FluidProperties(
            name="空氣",
            density=1.204,
            dynamic_viscosity=1.81e-5,
            kinematic_viscosity=1.505e-5,
        ),
        "水": FluidProperties(
            name="水",
            density=998.2,
            dynamic_viscosity=1.002e-3,
            kinematic_viscosity=1.004e-6,
        ),
        "機油": FluidProperties(
            name="機油", density=900, dynamic_viscosity=0.1, kinematic_viscosity=1.11e-4
        ),
        "汽油": FluidProperties(
            name="汽油",
            density=735,
            dynamic_viscosity=6.0e-4,
            kinematic_viscosity=8.17e-7,
        ),
        "液氮": FluidProperties(
            name="液氮",
            density=807,
            dynamic_viscosity=1.92e-4,
            kinematic_viscosity=2.38e-7,
        ),
    }

    # 常見材質特性
    MATERIAL_DATABASE = {
        "鋼": {"density": 7850, "thermal_conductivity": 50},
        "鋁": {"density": 2700, "thermal_conductivity": 160},
        "銅": {"density": 8960, "thermal_conductivity": 385},
        "鈦": {"density": 4500, "thermal_conductivity": 22},
        "複合材料": {"density": 1600, "thermal_conductivity": 15},
    }

    @staticmethod
    def calculate_direct(u_tau: float, y: float, nu: float) -> YPlusResult:
        """
        直接計算 y+

        Args:
            u_tau: 摩擦速度 (m/s)
            y: 牆距離 (m)
            nu: 運動黏度 (m²/s)

        Returns:
            YPlusResult
        """
        if nu <= 0:
            raise ValueError("運動黏度必須大於 0")
        if y < 0:
            raise ValueError("牆距離不能為負")
        if u_tau < 0:
            raise ValueError("摩擦速度不能為負")

        # 計算 y+
        y_plus = (u_tau * y) / nu

        # 判斷求解方法
        solver_method = YPlusCalculator._get_solver_method(y_plus)

        description = (
            f"摩擦速度: {u_tau:.6e} m/s\n牆距離: {y:.6e} m\n運動黏度: {nu:.6e} m²/s"
        )

        return YPlusResult(
            y_plus=y_plus,
            u_tau=u_tau,
            y=y,
            nu=nu,
            solver_method=solver_method,
            description=description,
        )

    @staticmethod
    def calculate_from_reynolds(
        velocity: float,
        characteristic_length: float,
        fluid: str = "空氣",
        wall_y: float = 1e-5,
        rho: Optional[float] = None,
        mu: Optional[float] = None,
        nu: Optional[float] = None,
    ) -> YPlusResult:
        """
        從雷諾數和流體特性計算 y+

        Args:
            velocity: 流速 (m/s)
            characteristic_length: 特徵長度 (直徑或弦長等) (m)
            fluid: 流體名稱
            wall_y: 牆距離 (m)
            rho: 流體密度 (kg/m³) - 可選，若不提供則使用預設值
            mu: 動力黏度 (Pa·s) - 可選
            nu: 運動黏度 (m²/s) - 可選

        Returns:
            YPlusResult
        """
        # 取得流體特性
        if rho is None or mu is None or nu is None:
            if fluid not in YPlusCalculator.FLUID_DATABASE:
                raise ValueError(f"未知流體: {fluid}")

            fluid_props = YPlusCalculator.FLUID_DATABASE[fluid]
            rho = rho or fluid_props.density
            mu = mu or fluid_props.dynamic_viscosity
            nu = nu or fluid_props.kinematic_viscosity

        # 計算雷諾數
        reynolds = (velocity * characteristic_length) / nu

        # 計算剪應力（使用 Fanning 摩擦係數估計）
        # 對於光滑管流，使用 Blasius 方程: f = 0.316 * Re^(-0.25)
        if reynolds < 1:
            friction_factor = 64 / reynolds  # 層流
        else:
            friction_factor = 0.316 * (reynolds**-0.25)  # Blasius

        # 計算壁面剪應力: τ_w = f * (ρ * V² / 2)
        tau_w = friction_factor * (rho * velocity**2 / 2)

        # 計算摩擦速度: u_τ = √(τ_w / ρ)
        u_tau = math.sqrt(abs(tau_w) / rho)

        # 使用直接計算方法
        return YPlusCalculator.calculate_direct(u_tau, wall_y, nu)

    @staticmethod
    def calculate_boundary_layer_velocity_profile(
        y_plus_array: np.ndarray, u_tau: float = 1.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        計算邊界層速度分布 (使用對數律)

        Args:
            y_plus_array: y+ 值陣列
            u_tau: 摩擦速度 (m/s)

        Returns:
            (y+ 陣列, 無量綱速度 u/u_τ 陣列)
        """
        u_plus = np.zeros_like(y_plus_array)

        # von Karman 常數和常數 C
        kappa = 0.41
        C = 5.0

        for i, yp in enumerate(y_plus_array):
            if yp < 5:
                # 黏性底層 (viscous sublayer): u+ = y+
                u_plus[i] = yp
            elif yp < 30:
                # 緩衝層 (buffer layer): 線性插值
                u_lam = yp
                u_log = (1 / kappa) * np.log(yp) + C
                weight = (yp - 5) / (30 - 5)
                u_plus[i] = u_lam * (1 - weight) + u_log * weight
            else:
                # 對數層 (logarithmic layer): u+ = (1/κ)ln(y+) + C
                u_plus[i] = (1 / kappa) * np.log(yp) + C

        return y_plus_array, u_plus

    @staticmethod
    def estimate_first_grid_height(
        desired_y_plus: float, u_tau: float, nu: float
    ) -> float:
        """
        根據目標 y+ 估計第一層網格高度

        Args:
            desired_y_plus: 目標 y+ 值
            u_tau: 摩擦速度 (m/s)
            nu: 運動黏度 (m²/s)

        Returns:
            第一層網格高度 (m)
        """
        if u_tau <= 0:
            raise ValueError("摩擦速度必須大於 0")

        # y = (y+ * ν) / u_τ
        y = (desired_y_plus * nu) / u_tau
        return y

    @staticmethod
    def _get_solver_method(y_plus: float) -> SolverMethod:
        """根據 y+ 值選擇求解方法"""
        if y_plus < 1:
            return SolverMethod.WALL_RESOLVED
        elif y_plus <= 5:
            return SolverMethod.HIGH_RESOLUTION
        elif 5 < y_plus <= 30:
            return SolverMethod.SMOOTH_WALL
        else:
            return SolverMethod.WALL_FUNCTIONS

    @staticmethod
    def get_available_fluids() -> list:
        """獲取可用流體列表"""
        return list(YPlusCalculator.FLUID_DATABASE.keys())

    @staticmethod
    def get_available_materials() -> list:
        """獲取可用材質列表"""
        return list(YPlusCalculator.MATERIAL_DATABASE.keys())

    @staticmethod
    def get_fluid_properties(fluid_name: str) -> Optional[FluidProperties]:
        """獲取流體屬性"""
        return YPlusCalculator.FLUID_DATABASE.get(fluid_name)

    @staticmethod
    def get_material_properties(material_name: str) -> Optional[Dict]:
        """獲取材質屬性"""
        return YPlusCalculator.MATERIAL_DATABASE.get(material_name)
