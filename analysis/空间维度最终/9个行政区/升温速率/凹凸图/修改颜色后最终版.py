import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ================================
# 【数据读取与预处理】
# ================================

# 读取升温速率数据文件
df = pd.read_csv(r"D:\PythonDrawing\数据计算\年升温速率.csv")

# 确保“升温速率”列为数值型，错误值转为 NaN 并填充
df['升温速率'] = pd.to_numeric(df['升温速率'], errors='coerce')
df = df.dropna(subset=['行政区', '年份', '升温速率'])  # 删除无效行

# 创建透视表：行=行政区，列=年份，值=升温速率
pivot_df = df.pivot(index='行政区', columns='年份', values='升温速率')

# 获取行政区列表和年份列表（排序）
districts = pivot_df.index.tolist()
years = sorted(pivot_df.columns.tolist())

# 补全缺失年份的数据（前向+后向填充）
pivot_df = pivot_df.reindex(columns=range(min(years), max(years) + 1))
pivot_df = pivot_df.fillna(method='ffill', axis=1).fillna(method='bfill', axis=1)

# ================================
# 【自定义颜色映射】
# ================================
# ✅ 使用 OWID 风格推荐的 9 种高区分度深色调
colors_owid = [
    '#34495e',
     '#a40a3c',
    '#fef8e6',
    '#95a792',
     '#5da0a2',
     '#86c1d4',
     '#bb5a5a',
     '#eaceb4',
    '#a2738c'
]

# 将颜色分配给每个行政区（按名称顺序固定）
district_colors = {district: colors_owid[i] for i, district in enumerate(districts)}

# ================================
# 【初始化图形布局】
# ================================
fig = go.Figure()

# 设置整体图表样式（模仿 Our World in Data 的极简风格）
fig.update_layout(
    title=dict(
        text="长沙市各行政区年升温速率动态演变<br><sub>1974–2024 年 · 动态折线图（仿 Our World in Data 风格）</sub>",
        x=0.02,
        y=0.96,
        xanchor='left',
        yanchor='top',
        font=dict(size=18, color='#222', family="SimHei, Arial, sans-serif")
    ),
    xaxis=dict(
        title="年份",
        range=[years[0] - 1, years[-1] + 1],
        tickmode='linear',
        dtick=5,
        showgrid=True,
        gridcolor='#eee',
        gridwidth=1,
        linecolor='#bbb',
        linewidth=1,
        mirror=True
    ),
    yaxis=dict(
        title="年升温速率 (°C/年)",
        range=[pivot_df.min().min() * 1.2, pivot_df.max().max() * 1.2],
        showgrid=True,
        gridcolor='#f0f0f0',
        gridwidth=1,
        linecolor='#bbb',
        linewidth=1,
        mirror=True
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    margin=dict(l=70, r=280, t=100, b=100),
    showlegend=False,
    hovermode='closest',
    width=1200,
    height=700
)

# ================================
# 【添加静态背景线（所有完整路径，浅灰色）】
# ================================
for district in districts:
    fig.add_trace(go.Scatter(
        x=years,
        y=pivot_df.loc[district],
        mode='lines',
        line=dict(width=1.2, color='rgba(150,150,150,0.3)'),
        name=district,
        hoverinfo='skip',
        showlegend=False
    ))

# ================================
# 【构建每一帧动画】
# ================================
frames = []

for idx, year in enumerate(years):
    frame_data = []

    for district in districts:
        partial_years = years[:idx + 1]
        partial_values = [pivot_df.loc[district, y] for y in partial_years]
        color = district_colors[district]

        frame_data.append(go.Scatter(
            x=partial_years,
            y=partial_values,
            mode='lines+markers',
            line=dict(width=3, color=color),
            marker=dict(size=8, color='white', line=dict(width=2, color=color)),
            name=district,
            hovertemplate=f"<b>{district}</b><br>年份: {partial_years[-1]}<br>"
                         f"升温速率: {partial_values[-1]:.4f}°C/年<extra></extra>"
        ))

    # 构建右侧排行榜 Top 3
    current_vals = pivot_df[year]
    top3_series = current_vals.sort_values(ascending=False).head(3)

    top3_html = "<br>".join([
        f"<span style='color:{district_colors[d]}'>"
        f"{'🥇' if i == 0 else '🥈' if i == 1 else '🥉'} <b>{d}</b>: {v:.4f}°C/年"
        f"</span>"
        for i, (d, v) in enumerate(top3_series.items())
    ])

    annotation_text = f"<b style='font-size:24px; color:#111;'>{year}</b><br>" \
                      f"<sup style='color:#555;'>年</sup><br><br>{top3_html}"

    frame_layout = go.Layout(
        annotations=[
            dict(
                x=1.22, xref="paper", y=0.95, yref="paper",
                text=annotation_text,
                align="left",
                font=dict(size=13, family="Arial"),
                bordercolor="#ddd",
                borderwidth=1,
                bgcolor="#fafafa",
                opacity=0.98,
                showarrow=False
            )
        ],
        title=dict(text=f"长沙市各行政区年升温速率动态演变 - {year}年")
    )

    frames.append(go.Frame(
        data=frame_data,
        layout=frame_layout,
        name=str(year)
    ))

# 注入所有帧
fig.frames = frames

# ================================
# 【设置初始状态】
# ================================
first_year = years[0]
initial_traces = []

for district in districts:
    val = pivot_df.loc[district, first_year]
    color = district_colors[district]
    initial_traces.append(go.Scatter(
        x=[first_year],
        y=[val],
        mode='lines+markers',
        line=dict(width=3, color=color),
        marker=dict(size=8, color='white', line=dict(width=2, color=color)),
        name=district,
        hovertemplate=f"<b>{district}</b><br>年份: {first_year}<br>升温速率: {val:.4f}°C/年<extra></extra>"
    ))

# 初始注解
top3_init = pivot_df[first_year].sort_values(ascending=False).head(3)
top3_text = "<br>".join([
    f"<span style='color:{district_colors[d]}'>"
    f"{'🥇' if i == 0 else '🥈' if i == 1 else '🥉'} <b>{d}</b>: {v:.4f}"
    f"</span>"
    for i, (d, v) in enumerate(top3_init.items())
])
initial_annotation = dict(
    x=1.02, xref="paper", y=0.95, yref="paper",
    text=f"<b style='font-size:24px;'>{first_year}</b><br><sup>年</sup><br><br>{top3_text}",
    align="left",
    font=dict(size=13),
    bordercolor="#ddd",
    borderwidth=1,
    bgcolor="#fafafa",
    opacity=0.98,
    showarrow=False
)

fig.update_layout(annotations=[initial_annotation])

# ================================
# 【播放控制按钮和滑块】
# ================================
fig.update_layout(
    updatemenus=[
        dict(
            type="buttons",
            direction="left",
            buttons=[
                dict(
                    label="▶️ 播放",
                    method="animate",
                    args=[None, {
                        "frame": {"duration": 500, "redraw": True},
                        "fromcurrent": True,
                        "transition": {"duration": 200}
                    }]
                ),
                dict(
                    label="⏸️ 暂停",
                    method="animate",
                    args=[[None], {
                        "frame": {"duration": 0, "redraw": False},
                        "mode": "immediate"
                    }]
                ),
                dict(
                    label="↺ 重置",
                    method="animate",
                    args=[[str(years[0])], {
                        "frame": {"duration": 0, "redraw": False},
                        "mode": "immediate"
                    }]
                )
            ],
            pad={"r": 10, "t": 10},
            x=0.05,
            y=-0.25,
            xanchor="left",
            yanchor="top"
        )
    ],
    sliders=[dict(
        active=0,
        currentvalue={"visible": False},
        pad={"t": 30},
        len=0.8,
        x=0.1,
        y=-0.05,
        steps=[
            dict(
                label=str(y),
                method="animate",
                args=[[str(y)], {
                    "frame": {"duration": 300, "redraw": True},
                    "mode": "immediate"
                }]
            ) for y in years
        ]
    )]
)

# ================================
# 【保存为 HTML 文件】
# ================================
output_path = r"D:\PythonDrawing\结果输出\长沙升温速率动态图_动态线条_深色版.html"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

fig.write_html(
    output_path,
    include_plotlyjs='cdn',
    config={
        'displayModeBar': True,
        'displaylogo': False,
        'modeBarButtonsToAdd': ['hoverClosestCartesian']
    }
)

# ================================
# 【打印完成信息】
# ================================
print("=" * 70)
print("🎉【Our World in Data 风格】动态折线图生成成功！")
print("=" * 70)
print(f"📁 输出路径: {output_path}")
print("\n✨ 图表特性:")
print("  ✔️ 动态增长线条（逐年延伸）")
print("  ✔️ OWID 风格深色调，9区颜色显著区分")
print("  ✔️ 实时年份+Top3 展示（带奖牌图标）")
print("  ✔️ 支持播放/暂停/重置/滑块拖动")
print("  ✔️ 无亮色干扰，适合学术展示")
print("\n🚀 使用方法:")
print("  1. 双击打开 HTML 文件")
print("  2. 点击 ▶️ 开始播放")
print("  3. 拖动滑块查看任意年份")
print("  4. 鼠标悬停查看详情")
print("  5. 右侧实时显示前三名")
print("=" * 70)
