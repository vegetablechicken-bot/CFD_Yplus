#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UTF-8 編碼驗證工具
驗證專案中所有文件的 UTF-8 編碼配置
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Tuple


class UTF8Validator:
    """UTF-8 編碼驗證工具"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.errors = []
        self.warnings = []
        self.success = []
    
    def validate_python_files(self) -> bool:
        """驗證 Python 文件的編碼聲明"""
        print("=" * 60)
        print("驗證 Python 文件編碼聲明")
        print("=" * 60)
        
        py_files = list(self.project_root.rglob("*.py"))
        py_files = [f for f in py_files if ".venv" not in str(f) and "__pycache__" not in str(f)]
        
        success_count = 0
        for py_file in py_files:
            with open(py_file, "rb") as f:
                first_two_lines = f.read(200).decode("utf-8", errors="ignore")
            
            has_encoding = "coding:" in first_two_lines or "coding=" in first_two_lines
            
            if has_encoding:
                self.success.append(f"✓ {py_file.relative_to(self.project_root)}")
                success_count += 1
            else:
                self.errors.append(f"✗ {py_file.relative_to(self.project_root)} - 缺少編碼聲明")
        
        print(f"✓ {success_count}/{len(py_files)} 文件有正確的編碼聲明")
        return len(self.errors) == 0
    
    def validate_json_files(self) -> bool:
        """驗證 JSON 文件的編碼"""
        print("\n" + "=" * 60)
        print("驗證 JSON 文件編碼")
        print("=" * 60)
        
        json_files = list(self.project_root.rglob("*.json"))
        json_files = [f for f in json_files if ".venv" not in str(f)]
        
        success_count = 0
        for json_file in json_files:
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    json.load(f)
                self.success.append(f"✓ {json_file.relative_to(self.project_root)}")
                success_count += 1
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                self.errors.append(f"✗ {json_file.relative_to(self.project_root)} - {str(e)}")
        
        print(f"✓ {success_count}/{len(json_files)} JSON 文件有效")
        return len(self.errors) == 0
    
    def validate_text_files(self) -> bool:
        """驗證文本文件的編碼"""
        print("\n" + "=" * 60)
        print("驗證文本文件編碼")
        print("=" * 60)
        
        text_extensions = [".txt", ".md", ".toml", ".ini", ".cfg"]
        text_files = []
        
        for ext in text_extensions:
            text_files.extend(self.project_root.rglob(f"*{ext}"))
        
        text_files = [f for f in text_files if ".venv" not in str(f) and ".git" not in str(f)]
        
        success_count = 0
        for text_file in text_files:
            try:
                with open(text_file, "r", encoding="utf-8") as f:
                    f.read()
                self.success.append(f"✓ {text_file.relative_to(self.project_root)}")
                success_count += 1
            except UnicodeDecodeError as e:
                self.errors.append(f"✗ {text_file.relative_to(self.project_root)} - {str(e)}")
        
        if text_files:
            print(f"✓ {success_count}/{len(text_files)} 文本文件有效")
        else:
            print("✓ 沒有額外的文本文件需要驗證")
        
        return len(self.errors) == 0
    
    def validate_json_chinese(self) -> bool:
        """驗證 JSON 中的中文字符保存正確"""
        print("\n" + "=" * 60)
        print("驗證 JSON 中文字符保存")
        print("=" * 60)
        
        json_files = list(self.project_root.rglob("*.json"))
        json_files = [f for f in json_files if ".venv" not in str(f)]
        
        has_chinese = False
        for json_file in sorted(json_files):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    content = f.read()
                    data = json.load(open(json_file, "r", encoding="utf-8"))
                    
                    # 檢查是否包含中文或是否有 Unicode 轉義
                    if any("\u4e00" <= c <= "\u9fff" for c in content):
                        has_chinese = True
                        self.success.append(f"✓ {json_file.relative_to(self.project_root)} - 中文字符正確保存")
                    elif "\\u" in content:
                        self.warnings.append(
                            f"⚠ {json_file.relative_to(self.project_root)} - "
                            "包含 Unicode 轉義序列(ensure_ascii=True)"
                        )
                    else:
                        self.success.append(f"✓ {json_file.relative_to(self.project_root)} - 有效")
            except Exception as e:
                self.errors.append(f"✗ {json_file.relative_to(self.project_root)} - {str(e)}")
        
        if has_chinese:
            print("✓ 中文字符正確保存（ensure_ascii=False）")
        else:
            print("✓ 未找到中文字符或 JSON 為空")
        
        return True
    
    def check_environment(self) -> bool:
        """檢查環境設置"""
        print("\n" + "=" * 60)
        print("檢查環境設置")
        print("=" * 60)
        
        env_checks = {
            "PYTHONIOENCODING": os.environ.get("PYTHONIOENCODING", "未設置"),
            "LANG": os.environ.get("LANG", "未設置"),
            "LC_ALL": os.environ.get("LC_ALL", "未設置"),
            "Python 版本": f"{sys.version_info.major}.{sys.version_info.minor}",
        }
        
        print(f"PYTHONIOENCODING: {env_checks['PYTHONIOENCODING']}")
        print(f"LANG: {env_checks['LANG']}")
        print(f"LC_ALL: {env_checks['LC_ALL']}")
        print(f"Python 版本: {env_checks['Python 版本']}")
        
        if "utf-8" not in env_checks["PYTHONIOENCODING"].lower():
            self.warnings.append("⚠ PYTHONIOENCODING 未設置為 UTF-8")
        
        return True
    
    def run_all_validations(self) -> bool:
        """運行所有驗證"""
        print("\n")
        print("╔" + "═" * 58 + "╗")
        print("║" + " " * 12 + "CFD y+ 計算器 UTF-8 編碼驗證" + " " * 15 + "║")
        print("╚" + "═" * 58 + "╝\n")
        
        all_passed = True
        
        # 運行驗證
        all_passed &= self.validate_python_files()
        all_passed &= self.validate_json_files()
        all_passed &= self.validate_text_files()
        all_passed &= self.validate_json_chinese()
        self.check_environment()
        
        # 輸出摘要
        print("\n" + "=" * 60)
        print("驗證摘要")
        print("=" * 60)
        
        print(f"\n✓ 成功: {len(self.success)} 項")
        if self.success and len(self.success) <= 10:
            for item in self.success[:10]:
                print(f"  {item}")
            if len(self.success) > 10:
                print(f"  ... 和 {len(self.success) - 10} 項")
        
        if self.warnings:
            print(f"\n⚠ 警告: {len(self.warnings)} 項")
            for item in self.warnings:
                print(f"  {item}")
        
        if self.errors:
            print(f"\n✗ 錯誤: {len(self.errors)} 項")
            for item in self.errors:
                print(f"  {item}")
        
        print("\n" + "=" * 60)
        
        if self.errors:
            print("❌ 驗證失敗！存在編碼問題")
            return False
        else:
            print("✅ 所有驗證通過！編碼配置正確")
            return True
    
    def print_recommendations(self):
        """打印建議"""
        if self.errors or self.warnings:
            print("\n" + "=" * 60)
            print("建議")
            print("=" * 60)
            
            if any("缺少編碼聲明" in e for e in self.errors):
                print("\n1. 為缺少編碼聲明的 Python 文件添加:")
                print("   # -*- coding: utf-8 -*-")
            
            if any("Unicode 轉義" in w for w in self.warnings):
                print("\n2. 在 JSON dump 時使用 ensure_ascii=False:")
                print("   json.dump(data, f, ensure_ascii=False, indent=2)")
            
            if "PYTHONIOENCODING" in str(self.warnings):
                print("\n3. 設置環境變數:")
                print("   # Windows:")
                print("   set PYTHONIOENCODING=utf-8")
                print("   # Linux/macOS:")
                print("   export PYTHONIOENCODING=utf-8")


def main():
    """主函數"""
    validator = UTF8Validator()
    success = validator.run_all_validations()
    
    if not success:
        validator.print_recommendations()
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
