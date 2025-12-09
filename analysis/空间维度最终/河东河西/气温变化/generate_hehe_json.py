# generate_hehe_json.py
import pandas as pd
import json
import os

csv_path = r"D:\PythonDrawing\数据计算\河东河西气温.csv"
json_path = r"D:\PythonDrawing\3D_长沙气温可视化\data\hehe_temp_timeline.json"

df = pd.read_csv(csv_path)
df.columns = ['地区', '年份', '年均温', '年平均最高气温', '年平均最低气温']

timeline_data = []

years = sorted(df['年份'].unique())
for year in years:
    yearly_data = df[df['年份'] == year]
    item = {
        "year": int(year),
        "data": []
    }
    for _, row in yearly_data.iterrows():
        item["data"].append({
            "name": row['地区'],
            "maxTemp": float(row['年平均最高气温']),
            "avgTemp": float(row['年均温']),
            "minTemp": float(row['年平均最低气温'])
        })
    timeline_data.append(item)

os.makedirs(os.path.dirname(json_path), exist_ok=True)
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(timeline_data, f, ensure_ascii=False, indent=2)

print(f"✅ 成功生成: {json_path}")
