# -*- coding: utf-8 -*-
"""
pytest 配置文件 - UTF-8 編碼設置
確保所有測試支持中文字符和正確的編碼
"""

import os
import sys
import pytest
import locale
from pathlib import Path

# 設置 UTF-8 編碼環境
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')

# 確保項目根目錄在路徑中
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


def pytest_configure(config):
    """pytest 初始化配置"""
    # 設置編碼文檔
    config.addinivalue_line(
        "markers", "encoding: marks tests related to UTF-8 encoding"
    )
    config.addinivalue_line(
        "markers", "chinese: marks tests with Chinese characters"
    )
    
    # 強制 UTF-8 輸出
    if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
    
    # 顯示當前編碼設置
    print()
    print("=" * 60)
    print("pytest UTF-8 編碼配置")
    print("=" * 60)
    print(f"PYTHONIOENCODING: {os.environ.get('PYTHONIOENCODING', '未設置')}")
    print(f"系統編碼: {sys.getdefaultencoding()}")
    print(f"文件系統編碼: {sys.getfilesystemencoding()}")
    print(f"locale: {locale.getlocale()}")
    print("=" * 60)
    print()


@pytest.fixture(scope="session", autouse=True)
def set_test_encoding():
    """自動設置測試編碼"""
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    

@pytest.fixture
def chinese_text():
    """提供中文測試文本"""
    return {
        'description': '高級可視化功能',
        'case_name': '流體特性計算',
        'result': '計算完成',
        'fluid': '水',
        'material': '鋼',
        'value': '邊界層速度分佈',
    }


@pytest.fixture
def utf8_test_data():
    """提供 UTF-8 測試數據"""
    return {
        'english': 'test value',
        'chinese': '測試數值',
        'mixed': 'Test 測試 Value',
        'emoji': '✅ ✓ ⚠',
        'symbols': '→ ↑ ← ↓',
        'math': '∑ ∫ ∂ ∇',
    }


class TestEncoding:
    """編碼相關測試"""
    
    @pytest.mark.encoding
    @pytest.mark.chinese
    def test_python_encoding_declaration(self):
        """測試 Python 文件編碼聲明"""
        py_files = list(Path(project_root).rglob("*.py"))
        py_files = [f for f in py_files if ".venv" not in str(f)]
        
        missing = []
        for py_file in py_files:
            with open(py_file, 'rb') as f:
                first_two_lines = f.read(200).decode('utf-8', errors='ignore')
            
            if 'coding:' not in first_two_lines and 'coding=' not in first_two_lines:
                if py_file.name not in ['__init__.py', 'conftest.py']:
                    missing.append(str(py_file.relative_to(project_root)))
        
        assert not missing, f"以下文件缺少編碼聲明: {missing}"
    
    @pytest.mark.encoding
    @pytest.mark.chinese
    def test_chinese_string_handling(self, chinese_text):
        """測試中文字符串處理"""
        for key, value in chinese_text.items():
            assert isinstance(value, str), f"{key} 不是字符串"
            assert len(value) > 0, f"{key} 為空"
            assert any('\u4e00' <= c <= '\u9fff' for c in value), f"{key} 中沒有中文字符"
    
    @pytest.mark.encoding
    def test_utf8_data_preservation(self, utf8_test_data):
        """測試 UTF-8 數據保留"""
        import json
        import tempfile
        
        # 將數據保存為 JSON
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', 
                                         suffix='.json', delete=False) as f:
            json.dump(utf8_test_data, f, ensure_ascii=False, indent=2)
            temp_file = f.name
        
        try:
            # 讀回並驗證
            with open(temp_file, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            
            for key, value in utf8_test_data.items():
                assert loaded_data[key] == value, f"{key} 在 JSON 往返中損壞"
        finally:
            Path(temp_file).unlink()
    
    @pytest.mark.encoding
    @pytest.mark.chinese
    def test_csv_encoding(self, chinese_text):
        """測試 CSV 中文編碼"""
        import csv
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', 
                                         suffix='.csv', newline='', delete=False) as f:
            fieldnames = list(chinese_text.keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerow(chinese_text)
            temp_file = f.name
        
        try:
            # 讀回並驗證
            with open(temp_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            assert len(rows) == 1, "CSV 行數不匹配"
            assert rows[0]['description'] == '高級可視化功能', "中文內容損壞"
        finally:
            Path(temp_file).unlink()
    
    @pytest.mark.encoding
    def test_stdout_encoding(self, capsys):
        """測試標準輸出編碼"""
        test_string = "測試中文輸出 - Test UTF-8"
        print(test_string)
        
        captured = capsys.readouterr()
        assert test_string in captured.out, "中文未正確打印到標準輸出"


# 定制 pytest 報告格式，支持中文
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """定制終端輸出摘要"""
    if exitstatus == 0:
        terminalreporter.write_sep(
            "=", "✅ 所有測試通過 UTF-8 編碼驗證", green=True
        )
    else:
        terminalreporter.write_sep(
            "=", "❌ 部分測試失敗，請檢查編碼配置", red=True
        )
