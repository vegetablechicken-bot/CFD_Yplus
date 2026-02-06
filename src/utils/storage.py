# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


class StorageManager:
    """數據持久化管理器"""

    def __init__(self, data_dir: str = "data"):
        """初始化存儲管理器"""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        self.history_file = self.data_dir / "history.json"
        self.library_file = self.data_dir / "library.json"

        # 初始化文件
        self._ensure_files_exist()

    def _ensure_files_exist(self):
        """確保數據文件存在"""
        if not self.history_file.exists():
            self._save_json(self.history_file, [])

        if not self.library_file.exists():
            # 創建預設參數庫
            default_library = self._create_default_library()
            self._save_json(self.library_file, default_library)

    def _create_default_library(self) -> List[Dict[str, Any]]:
        """創建預設參數庫"""
        return [
            {
                "id": "fluid_air_std",
                "type": "fluid",
                "name": "標準空氣 (20°C)",
                "density": 1.204,
                "dynamic_viscosity": 1.81e-5,
                "kinematic_viscosity": 1.505e-5,
                "notes": "標準大氣條件",
            },
            {
                "id": "fluid_water_std",
                "type": "fluid",
                "name": "水 (20°C)",
                "density": 998.2,
                "dynamic_viscosity": 1.002e-3,
                "kinematic_viscosity": 1.004e-6,
                "notes": "純淨水",
            },
            {
                "id": "fluid_oil",
                "type": "fluid",
                "name": "機油 (20°C)",
                "density": 900,
                "dynamic_viscosity": 0.1,
                "kinematic_viscosity": 1.11e-4,
                "notes": "標準機油",
            },
            {
                "id": "material_steel",
                "type": "material",
                "name": "鋼",
                "density": 7850,
                "thermal_conductivity": 50,
                "notes": "碳鋼",
            },
            {
                "id": "material_aluminum",
                "type": "material",
                "name": "鋁",
                "density": 2700,
                "thermal_conductivity": 160,
                "notes": "純鋁",
            },
            {
                "id": "material_copper",
                "type": "material",
                "name": "銅",
                "density": 8960,
                "thermal_conductivity": 385,
                "notes": "純銅",
            },
        ]

    def _save_json(self, filepath: Path, data: Any):
        """保存 JSON 文件"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load_json(self, filepath: Path) -> Any:
        """加載 JSON 文件"""
        if not filepath.exists():
            return None

        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    # 歷史記錄管理
    def add_history_record(self, record: Dict[str, Any]) -> None:
        """添加歷史記錄"""
        history = self._load_json(self.history_file) or []

        # 添加時間戳和 ID
        record["timestamp"] = datetime.now().isoformat()
        record["id"] = len(history) + 1

        history.append(record)
        self._save_json(self.history_file, history)

    def get_history_records(self) -> List[Dict[str, Any]]:
        """獲取所有歷史記錄"""
        return self._load_json(self.history_file) or []

    def delete_history_record(self, record_id: int) -> bool:
        """刪除指定 ID 的歷史記錄"""
        history = self._load_json(self.history_file) or []

        original_len = len(history)
        history = [r for r in history if r.get("id") != record_id]

        if len(history) < original_len:
            self._save_json(self.history_file, history)
            return True
        return False

    def clear_history(self) -> None:
        """清除所有歷史記錄"""
        self._save_json(self.history_file, [])

    def export_history_to_csv(self, filepath: str) -> None:
        """導出歷史記錄為 CSV"""
        import csv

        history = self.get_history_records()
        if not history:
            return

        # 獲取所有鍵
        fieldnames = set()
        for record in history:
            fieldnames.update(record.keys())
        fieldnames = sorted(list(fieldnames))

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(history)

    # 參數庫管理
    def add_library_item(self, item: Dict[str, Any]) -> None:
        """添加參數庫項目"""
        library = self._load_json(self.library_file) or []

        # 生成 ID
        item["id"] = f"custom_{len(library)}"

        library.append(item)
        self._save_json(self.library_file, library)

    def get_library_items(self, item_type: str = None) -> List[Dict[str, Any]]:
        """獲取參數庫項目"""
        library = self._load_json(self.library_file) or []

        if item_type:
            return [item for item in library if item.get("type") == item_type]

        return library

    def update_library_item(self, item_id: str, updated_data: Dict[str, Any]) -> bool:
        """更新參數庫項目"""
        library = self._load_json(self.library_file) or []

        for item in library:
            if item.get("id") == item_id:
                item.update(updated_data)
                self._save_json(self.library_file, library)
                return True

        return False

    def delete_library_item(self, item_id: str) -> bool:
        """刪除參數庫項目"""
        library = self._load_json(self.library_file) or []

        original_len = len(library)
        library = [item for item in library if item.get("id") != item_id]

        if len(library) < original_len:
            self._save_json(self.library_file, library)
            return True

        return False

    def get_library_item(self, item_id: str) -> Dict[str, Any]:
        """獲取指定 ID 的參數庫項目"""
        library = self._load_json(self.library_file) or []

        for item in library:
            if item.get("id") == item_id:
                return item

        return None
