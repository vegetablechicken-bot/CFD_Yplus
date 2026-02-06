#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""CFD y+ 計算器啟動腳本"""

import sys
import os

# 確保項目根目錄在 Python 路徑中
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 導入並運行主應用
from src.main import main  # noqa: E402

if __name__ == "__main__":
    main()
