# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QColor


class ThemeManager:
    """應用主題管理器"""

    # 主題配置
    THEMES = {
        "亮色": {
            "bg": QColor(240, 240, 240),
            "text": QColor(0, 0, 0),
            "accent": QColor(0, 120, 215),
            "secondary_bg": QColor(255, 255, 255),
            "border": QColor(200, 200, 200),
        },
        "深色": {
            "bg": QColor(30, 30, 30),
            "text": QColor(240, 240, 240),
            "accent": QColor(0, 150, 255),
            "secondary_bg": QColor(45, 45, 45),
            "border": QColor(70, 70, 70),
        },
        "高對比深色": {
            "bg": QColor(15, 15, 15),
            "text": QColor(255, 255, 255),
            "accent": QColor(0, 200, 255),
            "secondary_bg": QColor(40, 40, 40),
            "border": QColor(100, 100, 100),
        },
    }

    @staticmethod
    def apply_theme(app: QApplication, theme_name: str):
        """應用主題"""
        if theme_name not in ThemeManager.THEMES:
            theme_name = "亮色"

        theme = ThemeManager.THEMES[theme_name]

        # 創建樣式表
        stylesheet = f"""
        QMainWindow, QWidget {{
            background-color: {theme["bg"].name()};
            color: {theme["text"].name()};
        }}
        
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            border: 1px solid {theme["border"].name()};
            border-radius: 3px;
            padding: 3px;
        }}
        
        QPushButton {{
            background-color: {theme["accent"].name()};
            color: white;
            border: none;
            border-radius: 4px;
            padding: 6px 16px;
            font-weight: bold;
        }}
        
        QPushButton:hover {{
            background-color: {ThemeManager._lighten_color(theme["accent"], 1.2).name()};
        }}
        
        QPushButton:pressed {{
            background-color: {ThemeManager._darken_color(theme["accent"], 0.8).name()};
        }}
        
        QComboBox {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            border: 1px solid {theme["border"].name()};
            border-radius: 3px;
            padding: 3px;
            min-height: 25px;
        }}
        
        QComboBox::drop-down {{
            border: none;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            selection-background-color: {theme["accent"].name()};
            border: 1px solid {theme["border"].name()};
        }}
        
        QSpinBox, QDoubleSpinBox {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            border: 1px solid {theme["border"].name()};
            border-radius: 3px;
            padding: 3px;
        }}
        
        QLabel {{
            color: {theme["text"].name()};
        }}
        
        QGroupBox {{
            color: {theme["text"].name()};
            border: 1px solid {theme["border"].name()};
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 8px;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 3px 0 3px;
        }}
        
        QTableWidget, QTableWidgetItem {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            border: 1px solid {theme["border"].name()};
            gridline-color: {theme["border"].name()};
        }}
        
        QTableWidget::item:selected {{
            background-color: {theme["accent"].name()};
            color: white;
        }}
        
        QHeaderView::section {{
            background-color: {ThemeManager._blend_colors(theme["accent"], theme["secondary_bg"]).name()};
            color: {theme["text"].name()};
            padding: 4px;
            border: 1px solid {theme["border"].name()};
        }}
        
        QTabWidget::pane {{
            border: 1px solid {theme["border"].name()};
        }}
        
        QTabBar::tab {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            padding: 6px 20px;
            border: 1px solid {theme["border"].name()};
            margin-right: 2px;
        }}
        
        QTabBar::tab:selected {{
            background-color: {theme["accent"].name()};
            color: white;
        }}
        
        QTabBar::tab:hover {{
            background-color: {ThemeManager._lighten_color(theme["accent"], 1.1).name()};
        }}
        
        QMenuBar {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            border-bottom: 1px solid {theme["border"].name()};
        }}
        
        QMenuBar::item:selected {{
            background-color: {theme["accent"].name()};
        }}
        
        QMenu {{
            background-color: {theme["secondary_bg"].name()};
            color: {theme["text"].name()};
            border: 1px solid {theme["border"].name()};
        }}
        
        QMenu::item:selected {{
            background-color: {theme["accent"].name()};
            color: white;
        }}
        
        QScrollBar:vertical {{
            background-color: {theme["secondary_bg"].name()};
            width: 12px;
            border: 1px solid {theme["border"].name()};
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {theme["border"].name()};
            border-radius: 5px;
            min-height: 20px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {theme["accent"].name()};
        }}
        """

        app.setStyleSheet(stylesheet)

    @staticmethod
    def _lighten_color(color: QColor, factor: float = 1.2) -> QColor:
        """淡化顏色"""
        c = QColor(color)
        h, s, lightness_val, a = c.getHsl()
        # L 值範圍是 0-255，需要轉換到 0-100，運算後再轉回
        lightness = int(lightness_val * 100 / 255)  # 轉換為百分比
        lightness = min(100, int(lightness * factor))  # 應用因子
        new_l = int(lightness * 255 / 100)  # 轉換回 0-255 範圍
        c.setHsl(h, s, new_l, a)
        return c

    @staticmethod
    def _darken_color(color: QColor, factor: float = 0.8) -> QColor:
        """加深顏色"""
        c = QColor(color)
        h, s, lightness_val, a = c.getHsl()
        # L 值範圍是 0-255，需要轉換到 0-100，運算後再轉回
        lightness = int(lightness_val * 100 / 255)  # 轉換為百分比
        lightness = max(0, int(lightness * factor))  # 應用因子
        new_l = int(lightness * 255 / 100)  # 轉換回 0-255 範圍
        c.setHsl(h, s, new_l, a)
        return c

    @staticmethod
    def _blend_colors(color1: QColor, color2: QColor, ratio: float = 0.3) -> QColor:
        """混合兩種顏色"""
        r = int(color1.red() * ratio + color2.red() * (1 - ratio))
        g = int(color1.green() * ratio + color2.green() * (1 - ratio))
        b = int(color1.blue() * ratio + color2.blue() * (1 - ratio))
        return QColor(r, g, b)

    @staticmethod
    def get_available_themes() -> list:
        """獲取可用主題列表"""
        return list(ThemeManager.THEMES.keys())
