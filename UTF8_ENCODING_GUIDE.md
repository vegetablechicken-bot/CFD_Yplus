# UTF-8 編碼配置指南

本項目遵循 UTF-8 編碼標準，確保所有文字內容（包括中文）正確解析和顯示。

## 📋 編碼配置清單

### 1. 文件編碼標準

✅ **已配置項目**：
- **所有 Python 文件** (`.py`) - 文件頂部添加 UTF-8 聲明
  ```python
  # -*- coding: utf-8 -*-
  ```
  
- **JSON 文件** (`.json`) - 使用 UTF-8 保存，無 BOM

- **TOML 配置** (`pyproject.toml`, `*.toml`) - UTF-8 編碼

- **Markdown 文檔** (`.md`) - UTF-8 編碼

- **文本文件** (`.txt`) - UTF-8 編碼

### 2. Python 代碼讀寫操作

所有涉及文件 I/O 的代碼都明確指定編碼：

```python
# JSON 讀寫
with open(filepath, 'r', encoding='utf-8') as f:
    json.load(f)

with open(filepath, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# CSV 讀寫
with open(filepath, 'r', encoding='utf-8', newline='') as f:
    csv.DictReader(f)

with open(filepath, 'w', encoding='utf-8', newline='') as f:
    csv.DictWriter(f, fieldnames=fields)
```

### 3. 環境變數配置

#### Windows (Command Prompt)
```batch
set PYTHONIOENCODING=utf-8
chcp 65001
```

#### Windows (PowerShell)
```powershell
$env:PYTHONIOENCODING = "utf-8"
chcp 65001
```

#### Linux/macOS
```bash
export PYTHONIOENCODING=utf-8
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
```

#### 自動設置 (已配置在啟動腳本)
- `run.bat` - 自動設置 Windows 編碼
- `run.ps1` - 自動設置 PowerShell 環境

### 4. pytest 配置

在 `pytest.ini` 中已配置：

```ini
[pytest]
target-encoding = utf-8
log_cli = true
log_cli_format = %(asctime)s [%(levelname)8s] %(message)s
```

確保 pytest 輸出正確顯示中文，assertion 失敗信息和 log 中的中文不出現亂碼。

### 5. CI/CD 系統配置

#### GitHub Actions (Linux)
```yaml
env:
  LANG: en_US.UTF-8
  LC_ALL: en_US.UTF-8
  PYTHONIOENCODING: utf-8
```

#### GitHub Actions (Windows)
```powershell
chcp 65001
$env:PYTHONIOENCODING = "utf-8"
```

## 🔍 驗證編碼設置

### 檢查 Python 文件編碼聲明
```bash
# Linux/macOS
grep -r "# -\*- coding: utf-8 -\*-" src/

# PowerShell
Get-ChildItem -Recurse -Filter "*.py" src/ | 
  ForEach-Object { (Get-Content $_.FullName -Head 5) }
```

### 檢查文件編碼
```bash
# Linux
file -i src/**/*.py

# 驗證 JSON 沒有 BOM
hexdump -C data/library.json | head -1
```

### 測試中文輸出
```bash
# 直接運行
python -c "print('測試中文輸出')"

# 通過應用運行
./run.ps1  # Windows PowerShell
./run.bat  # Windows CMD
source run.sh  # Linux (如需要)
```

## 📝 編碼最佳實踐

1. **總是指定編碼**
   ```python
   # ✅ 正確
   with open(file, 'r', encoding='utf-8') as f:
       ...
   
   # ❌ 錯誤
   with open(file, 'r') as f:  # 使用系統預設編碼
       ...
   ```

2. **JSON 與中文字符**
   ```python
   # ✅ 正確 - 保留中文字符可讀性
   json.dump(data, f, ensure_ascii=False, indent=2)
   
   # ⚠️ 不推薦 - 中文變成 Unicode 轉義
   json.dump(data, f, ensure_ascii=True)
   ```

3. **CSV 編碼和換行**
   ```python
   # ✅ 正確 - 明確指定編碼和換行符
   with open(file, 'w', encoding='utf-8', newline='') as f:
       writer = csv.DictWriter(f, fieldnames)
   
   # ❌ 錯誤 - 可能導致額外空行
   with open(file, 'w', encoding='utf-8') as f:
       writer = csv.DictWriter(f, fieldnames)
   ```

4. **測試數據中文**
   ```python
   # 在測試中使用中文，驗證編碼正確
   def test_chinese_output():
       result = calculate("流體計算")
       assert "計算完成" in result
   ```

## 🚀 發佈和部署

### 打包應用
```bash
# 確保所有文件編碼正確
python -m build

# 驗證包中的文件編碼
tar -tzf dist/*.tar.gz | grep "\.py$"
```

### Docker 構建
```dockerfile
ENV PYTHONIOENCODING=utf-8
ENV LANG=C.UTF-8
RUN apt-get install -y locales && \
    locale-gen en_US.UTF-8
```

## ❓ 常見問題

**Q: 中文字符顯示為 `\uXXXX`**
- A: 檢查 `ensure_ascii=False` 是否設置在 `json.dump()` 中

**Q: CSV 文件打開時亂碼**
- A: 確保使用 `encoding='utf-8'` 打開，且 `newline=''` 設置

**Q: pytest 輸出出現亂碼**
- A: 設置 `PYTHONIOENCODING=utf-8` 環境變數

**Q: Windows 終端顯示為方塊**
- A: 執行 `chcp 65001` 切換到 UTF-8 代碼頁

## 📚 參考資源

- [PEP 263 - Python 編碼聲明](https://www.python.org/dev/peps/pep-0263/)
- [Python json 模塊文檔](https://docs.python.org/3/library/json.html)
- [Unicode 和中文處理](https://docs.python.org/3/howto/unicode.html)
- [EditorConfig 標準](https://editorconfig.org/)

## ✅ 狀態檢查清單

- [ ] 所有 `.py` 文件包含 `# -*- coding: utf-8 -*-` 聲明
- [ ] 所有 JSON 操作使用 `encoding='utf-8'`
- [ ] 所有 CSV 操作使用 `encoding='utf-8'` 和 `newline=''`
- [ ] 運行腳本設置 `PYTHONIOENCODING=utf-8`
- [ ] 本地環境設置了正確的 LOCALE
- [ ] pytest.ini 配置了 UTF-8 參數
- [ ] CI/CD 工作流配置了 UTF-8 環境
- [ ] 測試包含中文字符驗證
- [ ] EditorConfig 配置已應用
