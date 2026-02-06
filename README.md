# CFD y+ 計算器

<div align="center">

[![Lint & Quality](https://github.com/vegetablechicken-bot/CFD-Y-/actions/workflows/lint.yml/badge.svg)](https://github.com/vegetablechicken-bot/CFD-Y-/actions/workflows/lint.yml)
[![UTF-8 Tests](https://github.com/vegetablechicken-bot/CFD-Y-/actions/workflows/utf8-tests.yml/badge.svg)](https://github.com/vegetablechicken-bot/CFD-Y-/actions/workflows/utf8-tests.yml)
[![Python 3.14+](https://img.shields.io/badge/Python-3.14+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/vegetablechicken-bot/CFD-Y-.svg?style=social)](https://github.com/vegetablechicken-bot/CFD-Y-)
[![GitHub Forks](https://img.shields.io/github/forks/vegetablechicken-bot/CFD-Y-.svg?style=social)](https://github.com/vegetablechicken-bot/CFD-Y-)
[![GitHub Issues](https://img.shields.io/github/issues/vegetablechicken-bot/CFD-Y-.svg)](https://github.com/vegetablechicken-bot/CFD-Y-/issues)

</div>

---

一個功能完整的 Python CFD y+ 計算應用，基於 PySide6 構建。用於計算邊界層無量綱參數 y+，並支持網格獨立性研究和邊界條件優化。

## 🌟 主要功能

### 1. **直接計算模式**
- 使用公式 $y^+ = \frac{u_{\tau} \cdot y}{\nu}$ 直接計算 y+
- 輸入參數：摩擦速度、牆距離、運動黏度
- 自動判斷推薦求解方法

### 2. **流體特性計算模式**
- 從流體特性和流動條件計算 y+
- 支持多種預設流體（空氣、水、機油等）
- 自動計算雷諾數和摩擦速度
- 自動選擇最優求解策略

### 3. **邊界層可視化**
- 繪製 von Kármán 邊界層速度分布
- 展示黏性底層、緩衝層、對數層區域
- 支持自定義 y+ 範圍

### 4. **多工況對比與分析**
- 保存完整的計算歷史記錄
- 支持多個工況的並行對比
- 柱狀圖展示 y+ 值對比

### 5. **參數庫管理**
- 預設流體和材質參數庫
- 支持添加/編輯/刪除自定義項目
- JSON 格式持久化

### 6. **數據導入/導出**
- 支持 CFD 計算結果導入（JSON 格式）
- 導出計算歷史為 CSV
- 導出/導入完整設置

## 📋 求解方法建議

| y+ 範圍 | 求解方法 | 應用場景 |
|--------|---------|--------|
| y+ < 1 | 壁面貼體求解 | 精確模擬邊界層，適合學術研究 |
| 1 ≤ y+ ≤ 5 | 高網格密度 | **推薦**：工程應用首選 |
| 5 < y+ ≤ 30 | 光滑壁面估計 | 精度與效率平衡 |
| 30 < y+ < 300 | 壁面函數方法 | 計算效率優先 |
| y+ > 300 | 粗網格處理 | 只適合概念設計階段 |

## 🚀 快速開始

### 環境要求
- Python 3.14+
- uv 包管理器
- Windows/Linux/MacOS

### 安裝

1. **克隆或下載項目**
```bash
cd c:\Users\User\Desktop\code
```

2. **創建虛擬環境**
```bash
.\uv.exe venv .venv314 --python 3.14
```

3. **安裝依賴**
```bash
.\uv.exe pip install -p .venv314 -r requirements.txt
```

### 運行應用

#### 方式 1：使用 PowerShell 腳本
```bash
.\run.ps1
```

#### 方式 2：使用 Batch 腳本
```bash
.\run.bat
```

#### 方式 3：直接使用 uv
```bash
.\uv.exe run -p .venv314 python src/main.py
```

#### 方式 4：激活虛擬環境後運行
```bash
# Windows CMD
.venv314\Scripts\activate.bat
python src\main.py

# Windows PowerShell
.\.venv314\Scripts\Activate.ps1
python src\main.py
```

## 📖 使用指南

### 標籤頁 1：直接計算
1. 輸入摩擦速度 u_τ (m/s)
2. 輸入牆距離 y (m)
3. 輸入運動黏度 ν (m²/s)
4. 點擊「計算 y+」

**快速預設**：
- 高解析度（y+=1）：用於精確求解
- 壁面函數（y+=100）：用於粗網格求解

### 標籤頁 2：流體特性計算
1. 選擇流體（空氣/水/機油等）或手動輸入流體參數
2. 設定流速 V (m/s)
3. 設定特徵長度 D (直徑/弦長等)
4. 設定牆距離 y (m)
5. 點擊「計算 y+」

系統會自動：
- 計算雷諾數
- 計算摩擦速度
- 推薦求解方法

### 標籤頁 3：邊界層可視化
1. 輸入摩擦速度 u_τ
2. 設定 y+ 最大值
3. 點擊「繪製速度分布」

顯示內容：
- 無量綱速度 u+ 與 y+ 的關係
- 三個邊界層區域劃分
- 速度分布曲線

### 標籤頁 4：歷史記錄
- **刷新**：更新記錄列表
- **對比選中工況**：選擇多個工況繪製對比圖
- **導出為 CSV**：保存記錄用於進一步分析
- **清除全部**：刪除所有歷史記錄

### 標籤頁 5：參數庫
- **流體參數庫**：管理流體屬性
  - 密度、動力黏度、運動黏度
- **材質參數庫**：管理材質屬性
  - 密度、熱傳導係數
- 支持添加/編輯/刪除操作

## 🔧 項目結構

```
code/
├── src/
│   ├── main.py                  # 主應用入口
│   ├── models/
│   │   ├── __init__.py
│   │   └── calculator.py        # 核心計算模塊
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── direct_calculator.py # 直接計算頁面
│   │   ├── fluid_calculator.py  # 流體特性頁面
│   │   ├── history_tab.py       # 歷史記錄頁面
│   │   ├── library_tab.py       # 參數庫頁面
│   │   └── visualization.py     # 圖表可視化
│   └── utils/
│       ├── __init__.py
│       └── storage.py           # 數據持久化
├── data/
│   ├── history.json             # 計算歷史記錄
│   └── library.json             # 參數庫數據
├── pyproject.toml               # 項目配置
├── requirements.txt             # 依賴列表
├── run.bat                       # Batch 啟動腳本
├── run.ps1                       # PowerShell 啟動腳本
└── README.md                     # 本文件
```

## 📚 CFD y+ 理論

### 定義
y+（牆面距離無量綱參數）是描述計算網格點位置與壁面距離的無量綱數，用於評估邊界層網格的解析度。

### 基本公式
$$y^+ = \frac{u_{\tau} \cdot y}{\nu}$$

其中：
- **y+**：無量綱牆距（無單位）
- **u_τ**：摩擦速度 (m/s)
- **y**：物理牆距離 (m)
- **ν**：運動黏度 (m²/s)

### 摩擦速度計算
$$u_{\tau} = \sqrt{\frac{\tau_w}{\rho}}$$

其中：
- **τ_w**：壁面剪應力 (Pa)
- **ρ**：流體密度 (kg/m³)

### 典型應用例子

#### 翼型繞流
- 弦長：1 m
- 流速：100 m/s
- 雷諾數：Re ≈ 6.7 × 10^6
- 推薦 y+ = 1 對應的第一層網格：`~1 × 10^-6` m

#### 圓柱繞流
- 直徑：0.1 m
- 流速：10 m/s
- 雷諾數：Re ≈ 6.7 × 10^4
- 推薦 y+ = 1 對應的第一層網格：`~1 × 10^-5` m

## 🔌 依賴說明

| 包名 | 版本 | 用途 |
|-----|------|------|
| PySide6 | ≥6.6.2 | GUI 框架 |
| NumPy | ≥1.24.0 | 數值計算 |
| Matplotlib | ≥3.7.0 | 圖表繪製 |
| SciPy | ≥1.10.0 | 科學計算 |
| CoolProp | ≥6.4.1 | 流體物性 |
| Pandas | ≥2.0.0 | 數據處理 |

## 💾 數據存儲

### history.json
存儲計算歷史記錄
```json
[
  {
    "id": 1,
    "case_name": "直接計算_y+=0.5",
    "y_plus": 0.5,
    "u_tau": 1.0,
    "y": 5e-6,
    "nu": 1e-5,
    "method": "direct",
    "solver_method": "高網格密度 (1 ≤ y+ ≤ 5)",
    "timestamp": "2026-02-06T12:34:56.789123"
  }
]
```

### library.json
存儲流體和材質參數
```json
[
  {
    "id": "fluid_air_std",
    "type": "fluid",
    "name": "標準空氣 (20°C)",
    "density": 1.204,
    "dynamic_viscosity": 1.81e-5,
    "kinematic_viscosity": 1.505e-5,
    "notes": "標準大氣條件"
  }
]
```

## 🎓 常見問題

### Q: y+ 如何選擇？
**A:** 根據應用場景選擇：
- **精確邊界層研究**：y+ < 1（最高精度）
- **工程應用**：1 ≤ y+ ≤ 5（推薦）
- **計算效率優先**：30 < y+ < 300（壁面函數）

### Q: 第一層網格高度如何計算？
**A:** 使用公式：
$$y = \frac{y^+ \times \nu}{u_{\tau}}$$

在流體計算頁面中，系統會自動計算摩擦速度，從而可以反推第一層網格高度。

### Q: 如何導入 CFD 計算結果？
**A:** 
1. 將 CFD 結果轉換為 JSON 格式
2. 在菜單 → 文件 → 導入 CFD 計算結果
3. 選擇 JSON 文件
4. 系統自動添加到歷史記錄

### Q: 支持哪些流體？
**A:** 預設支持：
- 標準空氣 (20°C)
- 水 (20°C)
- 機油 (20°C)
- 汽油
- 液氮

也可以在參數庫中添加自定義流體。

## 📝 許可證

本項目為開源應用，歡迎使用、修改和分享。

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=vegetablechicken-bot/CFD-Y-&type=Date)](https://star-history.com/#vegetablechicken-bot/CFD-Y-&Date)

## 🤝 貢獻

如有建議或發現問題，歡迎反饋。

---

## 系統要求

- **作業系統**：Windows 10+、Linux、macOS
- **Python**：3.14+
- **套件管理器**：uv
- **虛擬環境**：.venv314
- **內存**：建議 2GB+
- **磁盤空間**：500MB+

## 性能提示

- 首次運行會初始化數據文件，可能需要數秒
- 圖表繪製取決於數據量和系統性能
- 大量歷史記錄（>1000 條）建議定期清理或導出

## 版本信息

- **應用版本**：1.0.0
- **發布日期**：2026-02-06
- **Python 版本**：3.14.0rc1
- **PySide6 版本**：6.10.2+

---

**祝您使用愉快！** 🎉
