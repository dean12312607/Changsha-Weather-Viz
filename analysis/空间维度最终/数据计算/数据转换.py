# generate_full_timeline.py
import pandas as pd
import json
import os

# 输入路径
csv_path = r"D:\PythonDrawing\数据计算\行政区气温情况.csv"
json_path = r"D:\PythonDrawing\可视化项目\data\changsha_temp_timeline.json"

# 读取数据
df = pd.read_csv(csv_path)
df.columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']

# 检查是否覆盖完整年份
all_years = list(range(1974, 2025))  # 1974 到 2024 共51年
missing_years = set(all_years) - set(df['年份'].unique())
if missing_years:
    print(f"⚠️ 警告：缺少以下年份数据：{sorted(missing_years)}")

# 构建时间序列
timeline_data = []
for year in all_years:
    yearly_data = df[df['年份'] == year]
    if yearly_data.empty:
        print(f"❌ 年份 {year} 没有数据，跳过...")
        continue  # 可改为插值填充（见下方建议）

    item = {
        "year": int(year),
        "data": [
            {"name": row['行政区'], "value": round(float(row['年均温']), 2)}
            for _, row in yearly_data.iterrows()
        ]
    }
    timeline_data.append(item)

# 保存为 JSON
os.makedirs(os.path.dirname(json_path), exist_ok=True)
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(timeline_data, f, ensure_ascii=False, indent=2)

print(f"✅ 成功生成完整时间线数据：{json_path}")
print(f"📊 共 {len(timeline_data)} 个年份已写入")
