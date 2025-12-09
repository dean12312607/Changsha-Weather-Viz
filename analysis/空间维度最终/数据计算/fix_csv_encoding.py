# -*- coding: utf-8 -*-
"""
✅ 强制输出带 BOM 的 UTF-8 CSV 文件
"""

import pandas as pd
import os

input_path = r"D:\PythonDrawing\数据计算\河东河西气温.csv"
output_path = r"D:\长沙3D气温可视化\Data\河东河西气温.csv"

# 检查输入
if not os.path.exists(input_path):
    print("❌ 输入文件不存在:", input_path)
    exit()

# 尝试读取
try:
    df = pd.read_csv(input_path, encoding='gbk')
except Exception as e:
    try:
        df = pd.read_csv(input_path, encoding='utf-8')
    except:
        print("无法读取文件，请确认格式")
        exit()

print("📄 前三行预览:")
print(df.head(3))

# 💾 关键步骤：手动写入 BOM + UTF-8 内容
with open(output_path, 'w', encoding='utf-8-sig') as f:
    df.to_csv(f, index=False)

print(f"\n✅ 成功保存为带 BOM 的 UTF-8 文件：{output_path}")

# 🔍 验证是否真的有 BOM
with open(output_path, 'rb') as f:
    raw = f.read(3)
    if raw[:3] == b'\xef\xbb\xbf':
        print("🟢 文件开头包含 UTF-8 BOM (EF BB BF) ✅")
    else:
        print("🔴 文件没有 BOM ❌")
