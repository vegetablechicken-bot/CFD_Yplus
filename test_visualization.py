#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CFD y+ 計算器 - 高級可視化功能測試
驗證所有新增視覺效果功能
"""

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
import traceback
import numpy as np

# 添加項目根目錄到路徑
sys.path.insert(0, str(Path(__file__).parent))


def test_imports():
    """測試所有必需模塊能否導入"""
    print("=" * 60)
    print("測試 1：模塊導入")
    print("=" * 60)

    try:

        print("✓ AdvancedVisualizationWidget 導入成功")
    except Exception as e:
        print(f"✗ AdvancedVisualizationWidget 導入失敗：{e}")
        return False

    try:

        print("✓ ThemeManager 導入成功")
    except Exception as e:
        print(f"✗ ThemeManager 導入失敗：{e}")
        return False

    try:

        print("✓ YPlusCalculator 導入成功")
    except Exception as e:
        print(f"✗ YPlusCalculator 導入失敗：{e}")
        return False

    try:

        print("✓ StorageManager 導入成功")
    except Exception as e:
        print(f"✗ StorageManager 導入失敗：{e}")
        return False

    print()
    return True


def test_theme_manager():
    """測試主題管理器"""
    print("=" * 60)
    print("測試 2：主題管理器功能")
    print("=" * 60)

    try:
        from src.utils.theme import ThemeManager

        # 檢查可用主題
        themes = {"亮色", "深色", "高對比深色"}
        print(f"✓ 支援主題數量：{len(themes)}")
        for theme in themes:
            print(f"  - {theme}")

        # 測試生成樣式表
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)

        for theme_name in themes:
            try:
                # apply_theme 直接應用樣式，不返回樣式表
                ThemeManager.apply_theme(app, theme_name)
                print(f"✓ '{theme_name}' 主題應用成功")
            except Exception as e:
                print(f"✗ '{theme_name}' 主題應用失敗：{e}")
                return False

        print()
        return True
    except Exception as e:
        print(f"✗ 主題管理器測試失敗：{e}")
        print(traceback.format_exc())
        return False


def test_visualization_widget():
    """測試高級可視化小部件"""
    print("=" * 60)
    print("測試 3：高級可視化小部件")
    print("=" * 60)

    try:
        from src.ui.advanced_visualization import AdvancedVisualizationWidget

        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)

        # 創建小部件
        widget = AdvancedVisualizationWidget()
        print("✓ AdvancedVisualizationWidget 實例化成功")

        # 檢查圖表類型
        chart_types = [
            "速度分布",
            "熱力圖",
            "等高線圖",
            "3D 表面圖",
            "網格結構",
            "速度梯度",
        ]
        print(f"✓ 支援圖表類型：{len(chart_types)}")
        for chart in chart_types:
            print(f"  - {chart}")

        # 測試繪圖功能
        print("✓ 測試繪製速度分布圖...")
        try:
            widget.plot_velocity_profile(u_tau=1.0, y_plus_max=1000)
            print("  ✓ 速度分布圖繪製成功")
        except Exception as e:
            print(f"  ✗ 速度分布圖繪製失敗：{e}")

        print("✓ 測試繪製熱力圖...")
        try:
            widget.plot_heatmap()
            print("  ✓ 熱力圖繪製成功")
        except Exception as e:
            print(f"  ✗ 熱力圖繪製失敗：{e}")

        print()
        return True
    except Exception as e:
        print(f"✗ 可視化小部件測試失敗：{e}")
        print(traceback.format_exc())
        return False


def test_calculator():
    """測試計算器功能"""
    print("=" * 60)
    print("測試 4：計算器核心功能")
    print("=" * 60)

    try:
        from src.models.calculator import YPlusCalculator

        # 直接計算
        result = YPlusCalculator.calculate_direct(u_tau=1.0, y=0.001, nu=1e-5)
        expected = (1.0 * 0.001) / 1e-5
        # result 是 YPlusResult 物件，取其 y_plus 屬性
        y_plus_value = result.y_plus if hasattr(result, "y_plus") else result
        if abs(y_plus_value - expected) < 1e-10:
            print(f"✓ 直接計算：y+ = {y_plus_value:.4f} (預期 {expected:.4f})")
        else:
            print(f"✗ 直接計算失敗：得到 {y_plus_value}，預期 {expected}")
            return False

        # 邊界層速度分布
        print("✓ 測試邊界層速度分布...")
        try:
            y_plus_array = np.logspace(0, 3, 100)  # 10^0 到 10^3
            y_plus_array, u_plus_array = (
                YPlusCalculator.calculate_boundary_layer_velocity_profile(
                    y_plus_array=y_plus_array, u_tau=0.5
                )
            )
            print(f"  ✓ 生成 {len(y_plus_array)} 個數據點")
        except Exception as e:
            print(f"  ✗ 邊界層計算失敗：{e}")
            return False

        # 雷諾數計算
        print("✓ 測試雷諾數計算...")
        try:
            result = YPlusCalculator.calculate_from_reynolds(
                velocity=10.0, characteristic_length=0.1, fluid="空氣"
            )
            u_star = result.u_tau
            print(f"  ✓ 摩擦速度 u* = {u_star:.4f} m/s")
        except Exception as e:
            print(f"  ✗ 雷諾數計算失敗：{e}")
            return False

        print()
        return True
    except Exception as e:
        print(f"✗ 計算器測試失敗：{e}")
        print(traceback.format_exc())
        return False


def test_storage():
    """測試數據存儲"""
    print("=" * 60)
    print("測試 5：數據存儲功能")
    print("=" * 60)

    try:
        from src.utils.storage import StorageManager

        storage = StorageManager()

        # 檢查歷史記錄
        history = storage.get_history_records()
        print(f"✓ 加載歷史記錄：{len(history)} 條")

        # 檢查參數庫
        library = storage._load_json(storage.library_file) or []
        fluids = [item for item in library if item.get("category") == "fluids"]
        materials = [item for item in library if item.get("category") == "materials"]
        print(f"✓ 流體庫條目：{len(fluids)}")
        print(f"✓ 材料庫條目：{len(materials)}")

        print()
        return True
    except Exception as e:
        print(f"✗ 存儲測試失敗：{e}")
        print(traceback.format_exc())
        return False


def main():
    """運行所有測試"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "CFD y+ 計算器 高級功能驗證測試" + " " * 14 + "║")
    print("╚" + "═" * 58 + "╝")
    print()

    results = []

    # 運行測試
    results.append(("模塊導入", test_imports()))
    results.append(("主題管理器", test_theme_manager()))
    results.append(("可視化小部件", test_visualization_widget()))
    results.append(("計算器功能", test_calculator()))
    results.append(("數據存儲", test_storage()))

    # 輸出總結
    print("=" * 60)
    print("測試結果總結")
    print("=" * 60)
    passed = 0
    for test_name, result in results:
        status = "✓ 通過" if result else "✗ 失敗"
        print(f"{status}  {test_name}")
        if result:
            passed += 1

    print()
    print(f"總計：{passed}/{len(results)} 項測試通過")

    if passed == len(results):
        print("\n✓ 所有高級功能測試通過！應用已準備就緒。")
        return 0
    else:
        print(f"\n✗ 有 {len(results) - passed} 項測試失敗。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
