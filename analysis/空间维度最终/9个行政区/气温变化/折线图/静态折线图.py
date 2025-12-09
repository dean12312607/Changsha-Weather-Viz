import pandas as pd
import plotly.graph_objects as go
import numpy as np
from scipy import stats
import os
import plotly.io as pio

# -----------------------------
# 1. 设置路径
# -----------------------------
file_path = r"D:\PythonDrawing\数据计算\行政区气温情况.csv"
output_html = r"D:\PythonDrawing\长沙各区年均温变化趋势_带回归线_协调配色.html"

# -----------------------------
# 2. 加载并处理数据
# -----------------------------
df = pd.read_csv(file_path)
df.columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']
df = df.sort_values(['行政区', '年份']).reset_index(drop=True)

districts = sorted(df['行政区'].unique())

# -----------------------------
# 3. 使用协调专业的发散配色（ColorBrewer RdBu 系列）
# -----------------------------
colors_brewer = [
    '#053061',  # 深蓝
    '#2166AC',
    '#4393C3',
    '#92C5DE',
    '#D1E5F0',
    '#FDDBC7',
    '#F4A582',
    '#D6604D',
    '#B2182B'  # 深红
]

n = len(districts)
if n <= len(colors_brewer):
    start_idx = (len(colors_brewer) - n) // 2
    selected_colors = colors_brewer[start_idx:start_idx + n]
else:
    selected_colors = [colors_brewer[i % len(colors_brewer)] for i in range(n)]

color_map = dict(zip(districts, selected_colors))

# -----------------------------
# 4. 创建图表
# -----------------------------
fig = go.Figure()

# 存储温度范围
all_temps = []

for district in districts:
    data = df[df['行政区'] == district].copy()
    x = data['年份'].values
    y = data['年均温'].values

    all_temps.extend(y.tolist())

    # ---------- 原始数据折线（细实线）----------
    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode='lines',
        name=district,
        line=dict(width=2.2, color=color_map[district]),
        hovertemplate='<b>%{meta}</b><br>年份: %{x}<br>年均温: %{y:.2f}°C<extra></extra>',
        meta=f"{district} 实际",
        showlegend=False
    ))

    # ---------- 线性回归趋势线（加粗虚线）----------
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
    trend_y = slope * x + intercept

    fig.add_trace(go.Scatter(
        x=x,
        y=trend_y,
        mode='lines',
        name=f'{district}_trend',
        line=dict(
            width=3.5,
            dash='dash',
            color=color_map[district]
        ),
        hovertemplate=(
                '<b>%{meta} 趋势</b><br>' +
                '斜率: %{customdata[0]:+.4f} °C/年<br>' +
                'R² = %{customdata[1]:.3f}<br>' +
                'p = %{customdata[2]:.2e}' +
                '<extra></extra>'
        ),
        customdata=[[slope, r_value ** 2, p_value]],
        meta=district,
        showlegend=False
    ))

# -----------------------------
# 5. 布局设置（极简 OWID 风格）
# -----------------------------
temp_min, temp_max = min(all_temps), max(all_temps)
margin = (temp_max - temp_min) * 0.1
y_range = [temp_min - margin, temp_max + margin]

fig.update_layout(
    title={
        'text': "长沙市各行政区年均温变化趋势<br><span style='font-size:13px'>实线：观测值 · 虚线：线性回归趋势</span>",
        'x': 0.01,
        'y': 0.98,
        'xanchor': 'left',
        'yanchor': 'top',
        'font': {'size': 18}
    },
    xaxis=dict(
        title="年份",
        tickmode='linear',
        dtick=10,
        showgrid=True,
        gridwidth=1,
        griddash='dot',
        gridcolor='#ccc',
        zeroline=False,
        fixedrange=True
    ),
    yaxis=dict(
        title="年均气温 (°C)",
        range=y_range,
        showgrid=True,
        gridwidth=1,
        griddash='dot',
        gridcolor='#ccc',
        zeroline=False,
        fixedrange=True
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="SimHei, Microsoft YaHei, Arial, sans-serif", size=13),
    margin=dict(l=60, r=200, t=100, b=60),  # 右侧留空间给图例
    hovermode="closest"
)

# -----------------------------
# 6. 添加右侧垂直图例（仅显示行政区名称 + 对应颜色条）
# -----------------------------
legend_x_start = 1.02
legend_y_start = 0.95
dy = 0.9 / (len(districts) + 1)

for i, district in enumerate(districts):
    y_pos = legend_y_start - i * dy
    color = color_map[district]

    # 绘制彩色线条（代表该区）
    fig.add_shape(
        type='line',
        x0=legend_x_start,
        y0=y_pos,
        x1=legend_x_start + 0.03,
        y1=y_pos,
        line=dict(color=color, width=3),
        xref='paper',
        yref='paper'
    )

    # 标注行政区名
    fig.add_annotation(
        x=legend_x_start + 0.04,
        y=y_pos,
        text=district,
        showarrow=False,
        xref='paper',
        yref='paper',
        xanchor='left',
        yanchor='middle',
        font=dict(size=12, color='black')
    )

# -----------------------------
# 7. 导出为独立 HTML 文件（注入中文字体）
# -----------------------------
extra_css = """
<style>
body, h1, h2, div, p, span {
    font-family: 'SimHei', 'Microsoft YaHei', 'Arial', sans-serif !important;
}
</style>
"""

full_html = pio.to_html(fig, include_plotlyjs='cdn', config={'displayModeBar': False})
full_html = full_html.replace('<body>', f'<body>{extra_css}')

with open(output_html, 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"✅ 成功生成含回归线的优化版折线图：{os.path.abspath(output_html)}")
print("📌 已包含：实际数据线 + 加粗虚线回归线 + 协调配色 + 右侧图例！")
