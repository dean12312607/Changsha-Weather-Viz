import pandas as pd
import plotly.graph_objects as go
import numpy as np
import os

from xlwings.constants import directions

# -----------------------------
# 1. 设置路径和数据
# -----------------------------
file_path = r"D:\PythonDrawing\数据计算\行政区气温情况.csv"
output_html = r"D:\PythonDrawing\长沙气温动态图.html"  # 输出的HTML文件路径

# 加载数据
df = pd.read_csv(file_path)
# 如果原始CSV无列名，请手动指定列名
df.columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']

# 排序
df = df.sort_values(['行政区', '年份']).reset_index(drop=True)

# 获取唯一值
districts = sorted(df['行政区'].unique())
years = sorted(df['年份'].unique())

# -----------------------------
# 2. 配色与样式（Our World in Data 风格）
# -----------------------------
COLORS = {
    'max': '#E04351',   # 红
    'avg': '#F5A623',   # 橙
    'min': '#4B88A2',   # 蓝
}

FONT_FAMILY = "Arial, sans-serif"

# 全局温度范围：用于固定 Y 轴，防止抖动，并确保最高温不被裁剪
global_min_temp = df[['年平均最低气温', '年均温', '年平均最高气温']].min().min()
global_max_temp = df[['年平均最低气温', '年均温', '年平均最高气温']].max().max()

# 添加一些边距（让顶部和底部有空间）
y_margin = (global_max_temp - global_min_temp) * 0.1
y_range = [global_min_temp - y_margin, global_max_temp + y_margin]

# -----------------------------
# 3. 创建图表框架 + 初始视图（第一个行政区的第一年）
# -----------------------------
first_district = districts[0]
initial_data = df[(df['行政区'] == first_district) & (df['年份'] <= years[0])]

fig = go.Figure()

# 添加三条初始折线（无填充）
fig.add_trace(go.Scatter(
    x=initial_data['年份'],
    y=initial_data['年平均最高气温'],
    mode='lines+markers',
    name='年平均最高气温',
    line=dict(color=COLORS['max'], width=2.5),
    marker=dict(size=4)
))

fig.add_trace(go.Scatter(
    x=initial_data['年份'],
    y=initial_data['年均温'],
    mode='lines+markers',
    name='年均温',
    line=dict(color=COLORS['avg'], width=3),
    marker=dict(size=5)
))

fig.add_trace(go.Scatter(
    x=initial_data['年份'],
    y=initial_data['年平均最低气温'],
    mode='lines+markers',
    name='年平均最低气温',
    line=dict(color=COLORS['min'], width=2.5),
    marker=dict(size=4)
))

# -----------------------------
# 4. 构建所有帧（按年推进 + 行政区切换）
# -----------------------------
frames = []
for year in years:
    for district in districts:
        data = df[(df['行政区'] == district) & (df['年份'] <= year)]
        if data.empty:
            continue

        x = data['年份']
        y_max = data['年平均最高气温']
        y_avg = data['年均温']
        y_min = data['年平均最低气温']

        frames.append(go.Frame(
            name=f"{district}_{year}",
            data=[
                go.Scatter(x=x, y=y_max),
                go.Scatter(x=x, y=y_avg),
                go.Scatter(x=x, y=y_min)
            ],
            layout=go.Layout(title_text=f"{district} 气温变化趋势 - 当前年份: {year}")
        ))

fig.frames = frames

# -----------------------------
# 5. 播放控制按钮 + 下拉菜单
# -----------------------------
play_buttons = [
    dict(
        label="▶️ 播放",
        method="animate",
        args=[None, dict(
            frame=dict(duration=300, redraw=True),      # 更短持续时间 → 更顺滑
            transition=dict(duration=200),              # 平滑过渡
            fromcurrent=True,
            mode='immediate'
        )]
    ),
    dict(
        label="⏸️ 暂停",
        method="animate",
        args=[[None], dict(frame=dict(duration=0), mode="immediate")]
    ),
    dict(
        label="⏮️ 重置",
        method="animate",
        args=[[f"{first_district}_{years[0]}"], dict(frame=dict(duration=0), mode="immediate")]
    )
]

# 下拉菜单：选择行政区
dropdown_buttons = []
for district in districts:
    dropdown_buttons.append(dict(
        label=district,
        method="animate",
        args=[[f"{district}_{y}" for y in years], dict(
            frame=dict(duration=300, redraw=True),
            transition=dict(duration=200),
            mode='immediate'
        )]
    ))

# -----------------------------
# 6. 更新布局（关键改进点）
# -----------------------------
fig.update_layout(
    title=f"<b>{first_district}</b> 气温变化趋势",
    title_font=dict(size=18),
    xaxis=dict(
        title="年份",
        range=[years[0] - 0.5, years[-1] + 0.5],
        dtick=5,
        gridcolor='rgba(0,0,0,0)',  # 关闭竖直线
        zeroline=False,
        tickfont=dict(size=11)
    ),
    yaxis=dict(
        title="气温 (°C)",
        range=y_range,  # 固定Y轴范围，防止跳动或截断
        gridcolor='#cccccc',
        gridwidth=1,
        griddash='dot',       # ★★ 水平虚线网格！★★
        zeroline=False,
        tickfont=dict(size=11)
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family=FONT_FAMILY, size=12),
    hovermode="x unified",
    margin=dict(l=60, r=30, t=80, b=100),
    updatemenus=[
        # 播放控制器
        dict(
            type="buttons",
            buttons=play_buttons,
            direction="left",
            pad=dict(t=50, r=10),
            x=0,
            xanchor="left",
            y=0,
            yanchor="top"
        ),
        # 下拉选择行政区
        dict(
            type="dropdown",
            buttons=dropdown_buttons,
            direction="down",

            showactive=True,
            active=0,
            x=0.02,
            xanchor="left",
            y=1.0,
            yanchor="top",
            font=dict(size=13)
        )
    ]
)

# -----------------------------
# 7. 导出为独立 HTML 文件
# -----------------------------
fig.write_html(
    output_html,
    config={
        'displayModeBar': True,
        'displayLogo': False,
        'modeBarButtonsToRemove': ['select2d', 'lasso2d']
    },
    include_plotlyjs='cdn',  # 使用 CDN 加载 JS，减小文件体积
    auto_open=True           # 运行后自动打开浏览器查看
)

print(f"✅ 成功生成 HTML 文件：{os.path.abspath(output_html)}")
print("👉 双击该文件即可在浏览器中打开，无需 Python 或服务器！")
