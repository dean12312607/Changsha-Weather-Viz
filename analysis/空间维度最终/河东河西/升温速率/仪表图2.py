import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import math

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
# 仪表盘角度设置：四分之三圆（270度）
start_angle = 225  # 开始角度（左下）
end_angle = 495  # 结束角度（右下），相当于-45度
total_angle = 270  # 总角度

gauge_min = 0.0
gauge_max = max(cumulative_hedong.max(), cumulative_hexi.max())
gauge_max = math.ceil(gauge_max * 2) / 2  # 向上取整到0.5

# 主要刻度（每 0.5°C）
major_ticks = np.arange(0, gauge_max + 0.5, 0.5)

# === 4. 创建子图 - 使用普通坐标系而不是极坐标系 ===
fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=("<span style='color:#e6550d; font-size:22px'><b>河东地区累计升温</b></span>",
                    "<span style='color:#3182bd; font-size:22px'><b>河西地区累计升温</b></span>"),
    horizontal_spacing=0.3,
    vertical_spacing=0.2
)


# === 5. 创建仪表盘函数 ===
def create_gauge_trace(year, is_hedong=True):
    """创建一个仪表盘的所有元素"""
    # 获取当前值
    if is_hedong:
        value = float(cumulative_hedong[year])
        color = '#e6550d'
    else:
        value = float(cumulative_hexi[year])
        color = '#3182bd'

    traces = []

    # 1. 绘制四分之三圆背景
    angles = np.linspace(start_angle, end_angle, 200)
    angles_rad = np.radians(angles)

    # 外圆半径
    radius_outer = 1.0
    # 内圆半径（用于创建环形）
    radius_inner = 0.2

    # 背景圆环（灰色）
    x_bg_outer = radius_outer * np.cos(angles_rad)
    y_bg_outer = radius_outer * np.sin(angles_rad)
    x_bg_inner = radius_inner * np.cos(angles_rad[::-1])
    y_bg_inner = radius_inner * np.sin(angles_rad[::-1])

    traces.append(go.Scatter(
        x=list(x_bg_outer) + list(x_bg_inner) + [x_bg_outer[0]],
        y=list(y_bg_outer) + list(y_bg_inner) + [y_bg_outer[0]],
        fill='toself',
        fillcolor='rgba(240, 240, 240, 0.3)',
        line=dict(color='#ccc', width=1),
        hoverinfo='skip',
        showlegend=False
    ))

    # 2. 绘制彩色刻度弧段
    # 颜色分段
    segments = [
        (0, gauge_max * 0.3, '#67e0e3'),
        (gauge_max * 0.3, gauge_max * 0.7, '#37a2da'),
        (gauge_max * 0.7, gauge_max, '#fd666d')
    ]

    for seg_min, seg_max, seg_color in segments:
        angle_start = start_angle + (seg_min - gauge_min) * total_angle / (gauge_max - gauge_min)
        angle_end = start_angle + (seg_max - gauge_min) * total_angle / (gauge_max - gauge_min)

        seg_angles = np.linspace(angle_start, angle_end, 50)
        seg_angles_rad = np.radians(seg_angles)

        # 弧段位置（在半径0.7到0.85之间）
        x_seg_outer = 0.85 * np.cos(seg_angles_rad)
        y_seg_outer = 0.85 * np.sin(seg_angles_rad)
        x_seg_inner = 0.70 * np.cos(seg_angles_rad[::-1])
        y_seg_inner = 0.70 * np.sin(seg_angles_rad[::-1])

        traces.append(go.Scatter(
            x=list(x_seg_outer) + list(x_seg_inner) + [x_seg_outer[0]],
            y=list(y_seg_outer) + list(y_seg_inner) + [y_seg_outer[0]],
            fill='toself',
            fillcolor=seg_color,
            line=dict(color=seg_color, width=0),
            hoverinfo='skip',
            showlegend=False
        ))

    # 3. 绘制刻度线
    # 主要刻度线
    for tick_val in major_ticks:
        tick_angle = start_angle + (tick_val - gauge_min) * total_angle / (gauge_max - gauge_min)
        tick_angle_rad = np.radians(tick_angle)

        # 刻度线从0.65到0.95
        x_tick = [0.65 * np.cos(tick_angle_rad), 0.95 * np.cos(tick_angle_rad)]
        y_tick = [0.65 * np.sin(tick_angle_rad), 0.95 * np.sin(tick_angle_rad)]

        traces.append(go.Scatter(
            x=x_tick,
            y=y_tick,
            mode='lines',
            line=dict(color='#333', width=2),
            hoverinfo='skip',
            showlegend=False
        ))

        # 刻度值（在半径1.05位置）
        x_text = 1.05 * np.cos(tick_angle_rad)
        y_text = 1.05 * np.sin(tick_angle_rad)

        traces.append(go.Scatter(
            x=[x_text],
            y=[y_text],
            mode='text',
            text=[f'{tick_val:.1f}'],
            textfont=dict(size=14, color='#333'),
            textposition='middle center',
            hoverinfo='skip',
            showlegend=False
        ))

    # 次要刻度线
    minor_ticks = []
    for i in range(len(major_ticks) - 1):
        minor_ticks.extend(np.linspace(major_ticks[i], major_ticks[i + 1], 5)[1:-1])

    for tick_val in minor_ticks:
        tick_angle = start_angle + (tick_val - gauge_min) * total_angle / (gauge_max - gauge_min)
        tick_angle_rad = np.radians(tick_angle)

        x_tick = [0.70 * np.cos(tick_angle_rad), 0.85 * np.cos(tick_angle_rad)]
        y_tick = [0.70 * np.sin(tick_angle_rad), 0.85 * np.sin(tick_angle_rad)]

        traces.append(go.Scatter(
            x=x_tick,
            y=y_tick,
            mode='lines',
            line=dict(color='#666', width=1),
            hoverinfo='skip',
            showlegend=False
        ))

    # 4. 绘制指针
    pointer_angle = start_angle + (value - gauge_min) * total_angle / (gauge_max - gauge_min)
    pointer_angle_rad = np.radians(pointer_angle)

    # 指针形状（箭头）
    # 指针长度
    pointer_length = 0.6
    # 指针宽度（角度）
    pointer_width = np.radians(10)

    # 指针三角形
    pointer_points = [
        (0, 0),  # 中心点
        (pointer_length * np.cos(pointer_angle_rad - pointer_width / 2),
         pointer_length * np.sin(pointer_angle_rad - pointer_width / 2)),
        (pointer_length * np.cos(pointer_angle_rad),
         pointer_length * np.sin(pointer_angle_rad)),
        (pointer_length * np.cos(pointer_angle_rad + pointer_width / 2),
         pointer_length * np.sin(pointer_angle_rad + pointer_width / 2))
    ]

    x_pointer = [p[0] for p in pointer_points]
    y_pointer = [p[1] for p in pointer_points]

    traces.append(go.Scatter(
        x=x_pointer,
        y=y_pointer,
        fill='toself',
        fillcolor=color,
        line=dict(color=color, width=2),
        hoverinfo='skip',
        showlegend=False
    ))

    # 5. 中心圆点
    traces.append(go.Scatter(
        x=[0],
        y=[0],
        mode='markers',
        marker=dict(size=20, color='#333'),
        hoverinfo='skip',
        showlegend=False
    ))

    # 6. 数值显示
    traces.append(go.Scatter(
        x=[0],
        y=[-0.3],
        mode='text',
        text=[f'{value:.3f}°C'],
        textfont=dict(size=28, color='#333', family='Arial'),
        textposition='middle center',
        hoverinfo='skip',
        showlegend=False
    ))

    return traces


# === 6. 构建动画帧 ===
frames = []

for year in years:
    # 创建河东仪表盘
    hedong_traces = create_gauge_trace(year, is_hedong=True)
    # 创建河西仪表盘
    hexi_traces = create_gauge_trace(year, is_hedong=False)

    # 合并所有trace
    frame_traces = []
    for trace in hedong_traces:
        frame_traces.append(trace)
    for trace in hexi_traces:
        # 为河西的trace设置偏移
        new_trace = trace.__class__()
        new_trace.update(trace.to_plotly_json())
        if hasattr(new_trace, 'x') and new_trace.x is not None:
            # 将河西仪表盘向右偏移2.5个单位
            new_trace.x = [x + 2.5 if isinstance(x, (int, float)) else [xi + 2.5 for xi in x]
                           for x in new_trace.x]
        frame_traces.append(new_trace)

    frames.append(go.Frame(data=frame_traces, name=str(year)))

# === 7. 添加初始状态 ===
initial_traces = create_gauge_trace(years[0], is_hedong=True)
for trace in initial_traces:
    fig.add_trace(trace, row=1, col=1)

initial_traces_hexi = create_gauge_trace(years[0], is_hedong=False)
for trace in initial_traces_hexi:
    # 为河西仪表盘添加偏移
    new_trace = trace.__class__()
    new_trace.update(trace.to_plotly_json())
    if hasattr(new_trace, 'x') and new_trace.x is not None:
        new_trace.x = [x + 2.5 if isinstance(x, (int, float)) else [xi + 2.5 for xi in x]
                       for x in new_trace.x]
    fig.add_trace(new_trace, row=1, col=2)

# === 8. 更新布局 ===
fig.update_layout(
    title=dict(
        text="<b>长沙河东与河西地区气候加速监测</b><br>"
             "<sub style='color:gray'>基于1974–2024年升温速率积分 · 动态演化趋势</sub>",
        font=dict(size=24, family='SimHei'),
        x=0.05,
        y=0.98,
        xanchor='left'
    ),
    paper_bgcolor='white',
    plot_bgcolor='white',
    font=dict(family='Arial', size=14, color='#333'),
    showlegend=False,
    width=1400,
    height=800,
    margin=dict(l=50, r=50, t=150, b=120),

    # 设置坐标轴范围
    xaxis=dict(
        range=[-1.5, 1.5],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        scaleanchor="y",
        scaleratio=1
    ),
    xaxis2=dict(
        range=[1.0, 4.0],  # 河西仪表盘x范围
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        scaleanchor="y2",
        scaleratio=1
    ),
    yaxis=dict(
        range=[-1.5, 1.5],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        scaleanchor="x",
        scaleratio=1
    ),
    yaxis2=dict(
        range=[-1.5, 1.5],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        scaleanchor="x2",
        scaleratio=1
    ),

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
            },
            {
                "args": [[str(years[0])], {"frame": {"duration": 300}}],
                "label": "⏮️ 重置",
                "method": "animate"
            }
        ]
    }],

    # === 年份滑块 ===
    sliders=[{
        "currentvalue": {
            "prefix": "<b>当前年份：</b>",
            "font": {"size": 18, "color": "#333"},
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
        "y": -0.12,
        "font": {"size": 14},
        "bgcolor": "#e9ecef",
        "bordercolor": "#ced4da",
        "borderwidth": 1
    }]
)

# === 9. 添加所有帧 ===
fig.frames = frames

# === 10. 添加单位说明 ===
fig.add_annotation(
    x=0.5, y=-0.18,
    text="累计升温值 (单位: °C)",
    showarrow=False,
    font=dict(size=16, color='#666', family='Arial'),
    xref='paper', yref='paper',
    xanchor='center',
    yanchor='middle'
)

# === 11. 添加颜色说明 ===
legend_colors = [
    ('低温段', '#67e0e3'),
    ('中温段', '#37a2da'),
    ('高温段', '#fd666d')
]

for i, (label, color) in enumerate(legend_colors):
    fig.add_annotation(
        x=0.5 + (i - 1) * 0.15,
        y=0.05,
        text=f"<span style='background-color:{color}; padding: 5px; border-radius: 3px; color: white'>{label}</span>",
        showarrow=False,
        font=dict(size=14),
        xref='paper', yref='paper',
        xanchor='center',
        yanchor='middle'
    )

# === 12. 保存为 HTML 文件 ===
html_path = os.path.join(output_dir, "气候加速仪表盘_最终完美版.html")
fig.write_html(
    html_path,
    config={
        'displayModeBar': False,
        'scrollZoom': True
    },
    include_plotlyjs='cdn',
    full_html=True
)

print(f"✅ 完美四分之三圆仪表盘已保存至：{html_path}")
print("\n🎯 主要特性：")
print("1. ✅ 真正的四分之三圆仪表盘（270度扇形）")
print("2. ✅ 箭头形状的指针，指向准确")
print("3. ✅ 刻度线和数字在仪表盘外侧")
print("4. ✅ 标题在各自仪表盘正上方")
print("5. ✅ 三色分段：蓝绿(低温) → 蓝(中温) → 红(高温)")
print("6. ✅ 完整的动画控制：播放/暂停/重置按钮")
print("7. ✅ 年份滑块可选择特定年份")
print("8. ✅ 数值显示在仪表盘下方")
print("\n📊 使用说明：")
print("1. 打开生成的HTML文件")
print("2. 点击播放按钮观看动画")
print("3. 使用滑块选择特定年份")
print("4. 指针会随年份变化而移动")
print("\n🎨 设计特点：")
print("- 左侧：红色仪表盘显示河东数据")
print("- 右侧：蓝色仪表盘显示河西数据")
print("- 刻度值显示在仪表盘外侧")
print("- 箭头指针指向当前温度值")