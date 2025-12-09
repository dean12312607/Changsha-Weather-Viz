import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# === 1. 设置路径与输出目录 ===
data_path = r"D:\PythonDrawing\数据计算\河东河西升温速率.csv"
output_dir = r"D:\PythonDrawing\output"
os.makedirs(output_dir, exist_ok=True)

# === 2. 读取并处理数据 ===
df = pd.read_csv(data_path)
df['年份'] = df['年份'].astype(int)
df['地区'] = df['地区'].str.replace('河东地区', '河东').str.replace('河西地区', '河西')

# 提取两个地区
hedong = df[df['地区'] == '河东'].set_index('年份')['升温速率'].sort_index()
hexi = df[df['地区'] == '河西'].set_index('年份')['升温速率'].sort_index()

# 时间范围
start_year, end_year = 1974, 2024
years = list(range(start_year, end_year + 1))

# 补全缺失值 + 插值
hedong_full = hedong.reindex(years).interpolate().bfill()
hexi_full = hexi.reindex(years).interpolate().bfill()

# 计算累计升温（单位：℃）
cumulative_hedong = hedong_full.cumsum().round(3)
cumulative_hexi = hexi_full.cumsum().round(3)

# === 3. 设定仪表参数 ===
gauge_min = 0.0
gauge_max = max(cumulative_hedong.max(), cumulative_hexi.max())
gauge_max = np.ceil(gauge_max * 10) / 10  # 向上取整

# 主要刻度（每 0.5°C）
major_ticks = np.arange(0, gauge_max + 0.5, 0.5)

# === 4. 自定义颜色梯度（ECharts 风格）===
def get_step_color(value, total_max):
    if value < total_max * 0.3:
        return '#67e0e3'
    elif value < total_max * 0.7:
        return '#37a2da'
    else:
        return '#fd666d'

steps = []
for i in range(1, len(major_ticks)):
    start_val = major_ticks[i-1]
    end_val = major_ticks[i]
    color = get_step_color((start_val + end_val)/2, gauge_max)
    steps.append({'range': [start_val, end_val], 'color': color})

# === 5. 创建双仪表子图 ===
fig = make_subplots(
    rows=1, cols=2,
    specs=[[{"type": "indicator"}, {"type": "indicator"}]],
    subplot_titles=("河东地区", "河西地区"),
    horizontal_spacing=0.3
)

# === 6. 构建动画帧 ===
frames = []

for year in years:
    cum_hedong = float(cumulative_hedong[year])
    cum_hexi = float(cumulative_hexi[year])

    frame_data = [
        go.Indicator(
            mode="gauge+number",
            value=cum_hedong,
            number={'valueformat': '.3f', 'suffix': ' °C', 'font': {'size': 52}},
            title={'text': '<b>河东</b>', 'font': {'size': 20}},
            gauge={
                'axis': {'range': [gauge_min, gauge_max], 'tickvals': [], 'showticklabels': False},
                'bar': {'color': 'rgba(0,0,0,0)'},
                'bgcolor': 'white',
                'borderwidth': 0,
                'steps': steps,
                'threshold': {
                    'line': {'color': '#e6550d', 'width': 8},
                    'thickness': 0.8,
                    'value': cum_hedong
                }
            }
        ),
        go.Indicator(
            mode="gauge+number",
            value=cum_hexi,
            number={'valueformat': '.3f', 'suffix': ' °C', 'font': {'size': 52}},
            title={'text': '<b>河西</b>', 'font': {'size': 20}},
            gauge={
                'axis': {'range': [gauge_min, gauge_max], 'tickvals': [], 'showticklabels': False},
                'bar': {'color': 'rgba(0,0,0,0)'},
                'bgcolor': 'white',
                'borderwidth': 0,
                'steps': steps,
                'threshold': {
                    'line': {'color': '#3182bd', 'width': 8},
                    'thickness': 0.8,
                    'value': cum_hexi
                }
            }
        )
    ]
    frames.append(go.Frame(data=frame_data, name=str(year)))

# === 7. 添加初始状态 ===
fig.add_trace(frames[0].data[0], row=1, col=1)
fig.add_trace(frames[0].data[1], row=1, col=2)

# === 8. 使用 Scatter 绘制白色刻度短线 + annotations 加数字 ===
angle_per_unit = 180 / (gauge_max - gauge_min)

# 半径设置
radius_inner = 0.35
radius_outer = 0.40
radius_text = 0.45

# ===== 河东表盘：添加刻度短线和标签 =====
center_x_hedong = 0.25
center_y = 0.5

for val in major_ticks:
    angle_deg = 180 - (val - gauge_min) * angle_per_unit
    angle_rad = np.radians(angle_deg)

    # 内端点
    x_in = center_x_hedong + radius_inner * np.cos(angle_rad)
    y_in = center_y + radius_inner * np.sin(angle_rad)
    # 外端点
    x_out = center_x_hedong + radius_outer * np.cos(angle_rad)
    y_out = center_y + radius_outer * np.sin(angle_rad)
    # 文字位置
    x_txt = center_x_hedong + radius_text * np.cos(angle_rad)
    y_txt = center_y + radius_text * np.sin(angle_rad)

    # 添加短线（白色线段）
    fig.add_shape(
        type='line',
        x0=x_in, y0=y_in,
        x1=x_out, y1=y_out,
        line=dict(color='white', width=2),
        xref='paper', yref='paper',
        layer='above'
    )

    # 添加数字标注
    fig.add_annotation(
        x=x_txt, y=y_txt,
        text=str(val),
        showarrow=False,
        font=dict(size=16, color='#333', family='Arial'),
        xref='paper', yref='paper',
        xanchor='center', yanchor='middle'
    )

# ===== 河西表盘：添加刻度短线和标签 =====
center_x_hexi = 0.75

for val in major_ticks:
    angle_deg = 180 - (val - gauge_min) * angle_per_unit
    angle_rad = np.radians(angle_deg)

    x_in = center_x_hexi + radius_inner * np.cos(angle_rad)
    y_in = center_y + radius_inner * np.sin(angle_rad)
    x_out = center_x_hexi + radius_outer * np.cos(angle_rad)
    y_out = center_y + radius_outer * np.sin(angle_rad)
    x_txt = center_x_hexi + radius_text * np.cos(angle_rad)
    y_txt = center_y + radius_text * np.sin(angle_rad)

    # 白色短线
    fig.add_shape(
        type='line',
        x0=x_in, y0=y_in,
        x1=x_out, y1=y_out,
        line=dict(color='white', width=2),
        xref='paper', yref='paper',
        layer='above'
    )

    # 数字标注
    fig.add_annotation(
        x=x_txt, y=y_txt,
        text=str(val),
        showarrow=False,
        font=dict(size=16, color='#333', family='Arial'),
        xref='paper', yref='paper',
        xanchor='center', yanchor='middle'
    )

# === 9. 更新布局 ===
fig.update_layout(
    title=dict(
        text="<b>长沙河东与河西地区气候加速监测</b><br>"
             "<sub style='color:gray'>基于1974–2024年升温速率积分 · 动态演化趋势</sub>",
        font=dict(size=24, family='SimHei'),
        x=0.05,
        y=0.95,
        xanchor='left'
    ),
    paper_bgcolor='white',
    plot_bgcolor='white',
    font=dict(family='Arial', size=14, color='#333'),
    showlegend=False,
    width=1400,
    height=700,
    margin=dict(l=100, r=80, t=160, b=120),

    # === 播放按钮 ===
    updatemenus=[{
        "type": "buttons",
        "x": 0.05,
        "y": 0.02,
        "pad": {"r": 10, "t": 10},
        "font": {"size": 14},
        "buttons": [
            {
                "args": [None, {"frame": {"duration": 300}, "fromcurrent": True}],
                "label": "▶️ 播放",
                "method": "animate"
            },
            {
                "args": [[None], {"frame": {"duration": 0}}],
                "label": "⏸️ 暂停",
                "method": "animate"
            }
        ]
    }],

    # === 年份滑块 ===
    sliders=[{
        "currentvalue": {
            "prefix": "<b>当前年份：</b>",
            "font": {"size": 18},
            "visible": True
        },
        "steps": [
            {
                "args": [[str(year)], {"transition": {"duration": 0}}],
                "method": "animate",
                "label": str(year),
                "value": str(year)
            } for year in years
        ],
        "x": 0.1,
        "len": 0.8,
        "y": -0.06,
        "font": {"size": 16}
    }]
)

# === 10. 添加所有帧 ===
fig.frames = frames

# === 11. 保存为 HTML 文件 ===
html_path = os.path.join(output_dir, "气候加速仪表盘_最终完美可运行版.html")
fig.write_html(
    html_path,
    config={'displayModeBar': False},
    include_plotlyjs='cdn',
    full_html=True
)
print(f"✅ 最终完美可运行版已保存至：{html_path}")
