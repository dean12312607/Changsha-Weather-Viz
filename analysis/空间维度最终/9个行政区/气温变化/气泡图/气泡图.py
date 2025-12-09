import pandas as pd
import plotly.graph_objects as go
import numpy as np
import os

# -----------------------------
# 1. 设置路径
# -----------------------------
file_path_temp = r"D:\PythonDrawing\数据计算\行政区气温情况.csv"
file_path_trend = r"D:\PythonDrawing\数据计算\年升温速率.csv"
output_html = r"D:\PythonDrawing\长沙各区气温特征综合气泡图.html"

# -----------------------------
# 2. 加载并处理基础气温数据
# -----------------------------
# 气温数据
df_temp = pd.read_csv(file_path_temp)
df_temp.columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']

# 计算每个行政区：
# - X: 1974-2024 平均年均温（基础温度）
# - Size: 年均温标准差（波动程度）
summary = df_temp.groupby('行政区').agg(
    基础温度水平=('年均温', 'mean'),
    温度波动程度=('年均温', 'std')
).reset_index()

# -----------------------------
# 3. 加载升温速率数据（Y轴）
# -----------------------------
df_trend = pd.read_csv(file_path_trend)
df_trend.columns = ['行政区', '年份', '升温速率']

# 取每个行政区最新的“升温速率”（或唯一记录）
trend_data = df_trend.groupby('行政区').last()['升温速率'].reset_index()
trend_data.columns = ['行政区', '升温速率']

# 合并所有数据
data = pd.merge(summary, trend_data, on='行政区', how='inner')
data = data.dropna()

# 排序：按升温速率升序（冷→热）
data = data.sort_values('升温速率').reset_index(drop=True)

# 确保至少有一个数据点
if len(data) == 0:
    raise ValueError("未能合并任何有效数据，请检查两个CSV文件是否匹配。")

# -----------------------------
# 4. 配色方案（Our World in Data 风格：蓝→红渐变）
# -----------------------------
n = len(data)
colors = []

for i in range(n):
    norm = i / (n - 1) if n > 1 else 0.5
    # 蓝 (#4B88A2) → 红 (#E04351)
    r = int((1 - norm) * 0x4B + norm * 0xE0)
    g = int((1 - norm) * 0x88 + norm * 0x43)
    b = int((1 - norm) * 0xA2 + norm * 0x51)
    color_hex = f"#{r:02X}{g:02X}{b:02X}"
    colors.append(color_hex)

data['颜色'] = colors

# 气泡大小归一化（避免过大或过小）
size_raw = data['温度波动程度'].values
min_size, max_size = 15, 50
normalized_size = min_size + (max_size - min_size) * (size_raw - size_raw.min()) / (
    (size_raw.max() - size_raw.min()) if size_raw.max() != size_raw.min() else 1
)
data['气泡大小'] = normalized_size

# -----------------------------
# 5. 创建气泡图
# -----------------------------
fig = go.Figure()

# 添加所有气泡
for _, row in data.iterrows():
    fig.add_trace(go.Scatter(
        x=[row['基础温度水平']],
        y=[row['升温速率']],
        mode='markers+text',
        name=row['行政区'],
        text=[row['行政区']],
        textposition="top center",
        textfont=dict(size=10),
        marker=dict(
            size=row['气泡大小'],
            color=row['颜色'],
            opacity=0.8,
            line=dict(width=1.5, color='white')  # 白边更清晰
        ),
        hovertemplate=(
            '<b>%{meta[0]}</b><br>' +
            '平均温度: %{x:.2f}°C<br>' +
            '升温速率: %{y:.4f} °C/年<br>' +
            '温度波动（标准差）: %{meta[1]:.2f}°C' +
            '<extra></extra>'
        ),
        meta=[row['行政区'], row['温度波动程度']],
        showlegend=False
    ))

# -----------------------------
# 6. 布局设置（Our World in Data 极简风格）
# -----------------------------
fig.update_layout(
    title={
        'text': "长沙市各行政区气温特征综合分析<br><span style='font-size:13px'>X: 平均温度水平 · Y: 升温速率 · 大小: 温度波动 · 颜色: 行政区</span>",
        'x': 0.02,
        'y': 0.96,
        'xanchor': 'left',
        'yanchor': 'top',
        'font': {'size': 18}
    },
    xaxis=dict(
        title="1974–2024 平均年均温 (°C)",
        showgrid=True,
        gridwidth=1,
        griddash='dot',
        gridcolor='#ccc',
        zeroline=False,
        tickfont=dict(size=12),
        fixedrange=True
    ),
    yaxis=dict(
        title="年均升温速率 (°C/年)",
        showgrid=True,
        gridwidth=1,
        griddash='dot',
        gridcolor='#ccc',
        zeroline=False,
        tickformat=".4f",
        tickfont=dict(size=12),
        fixedrange=True
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="SimHei, Microsoft YaHei, Arial, sans-serif", size=13),
    margin=dict(l=60, r=30, t=100, b=60),
    hovermode="closest",

    # 添加参考线（可选：全市平均）
    shapes=[
        # 水平虚线：平均升温速率
        dict(
            type="line",
            xref="paper", x0=0, x1=1,
            yref="y", y0=data['升温速率'].mean(), y1=data['升温速率'].mean(),
            line=dict(color="gray", width=1, dash="dash"),
            layer='below'
        ),
        # 垂直虚线：平均温度
        dict(
            type="line",
            xref="x", x0=data['基础温度水平'].mean(), x1=data['基础温度水平'].mean(),
            yref="paper", y0=0, y1=1,
            line=dict(color="gray", width=1, dash="dash"),
            layer='below'
        )
    ]
)

# -----------------------------
# 7. 导出为独立 HTML（注入中文字体 CSS）
# -----------------------------
import plotly.io as pio

# 自定义 CSS 强制使用中文字体
extra_css = """
<style>
    body, div, p, span, td {
        font-family: 'SimHei', 'Microsoft YaHei', 'Arial', sans-serif !important;
    }
</style>
"""

full_html = pio.to_html(fig, include_plotlyjs='cdn', config={'displayModeBar': False})
full_html = full_html.replace('<body>', f'<body>{extra_css}')

with open(output_html, 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"✅ 成功生成气泡图：{os.path.abspath(output_html)}")
print("📌 已包含：基础温度、升温趋势、波动大小、颜色区分 —— OWID 风格！")
