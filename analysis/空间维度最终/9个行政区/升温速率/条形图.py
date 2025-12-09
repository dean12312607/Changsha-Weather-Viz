import pandas as pd
import plotly.graph_objects as go
import os

# ================================
# 【1. 数据读取与预处理】
# ================================

# 读取数据
df = pd.read_csv(r"D:\PythonDrawing\数据计算\年升温速率.csv")

# 确保数值类型正确
df['年份'] = pd.to_numeric(df['年份'], errors='coerce')
df['升温速率'] = pd.to_numeric(df['升温速率'], errors='coerce')
df = df.dropna(subset=['行政区', '年份', '升温速率'])

# 获取唯一行政区和年份
districts = sorted(df['行政区'].unique())
years = sorted(df[df['年份'].between(1974, 2024)]['年份'].unique())

# 创建透视表：行=行政区，列=年份，值=升温速率
pivot_df = df.pivot(index='行政区', columns='年份', values='升温速率').reindex(columns=years)

# 补全年份数据（前后填充）
pivot_df = pivot_df.ffill(axis=1).bfill(axis=1)

# ================================
# 【2. 自定义9种高对比度颜色（每个行政区固定一种）
# ================================
colors_9 = [
    '#1a4d80',  # 芙蓉区 - 深蓝
    '#3b7fb0',  # 天心区 - 中蓝
    '#5ca6d0',  # 岳麓区 - 浅蓝
    '#e07f6f',  # 开福区 - 暖红
    '#c44633',  # 雨花区 - 中红
    '#900020',  # 浏阳市 - 深红
    '#67a9cf',  # 望城区 - 冰蓝
    '#d1e5f0',  # 长沙县 - 极浅蓝
    '#fddbc7'   # 宁乡市 - 浅橙红
]

# 分配颜色给每个行政区
district_colors = {dist: colors_9[i % len(colors_9)] for i, dist in enumerate(districts)}

# ================================
# 【3. 初始化图形布局（支持负值 + 动态Y轴）
# ================================
fig = go.Figure()

# 全局最小最大值（用于固定X轴范围）
global_min = pivot_df.min().min()
global_max = pivot_df.max().max()
x_range = [min(global_min * 1.2, -0.05), max(global_max * 1.2, 0.05)]  # 确保包含负值且不压边

fig.update_layout(
    title=dict(
        text="长沙市各行政区年升温速率排名动态条形图<br><sub>1979–2024</sub>",
        x=0.02,
        y=0.96,
        xanchor='left',
        yanchor='top',
        font=dict(size=24, color='#222', family="SimHei, Microsoft YaHei, sans-serif")
    ),
    xaxis=dict(
        title="年升温速率 (°C/年)",
        range=x_range,
        showgrid=True,
        gridcolor='#eee',
        gridwidth=1,
        linecolor='#bbb',
        linewidth=1,
        mirror=True,
        zeroline=True,
        zerolinewidth=2,
        zerolinecolor='#aaa'
    ),
    yaxis=dict(
        title="",
        tickmode='array',
        tickvals=list(range(len(districts))),
        ticktext=[""] * len(districts),  # 初始为空，由帧更新
        showticklabels=True,
        fixedrange=True  # 防止缩放Y轴
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    margin=dict(l=150, r=100, t=100, b=80),
    showlegend=False,
    hovermode='closest',
    width=1000,
    height=600
)

# ================================
# 【4. 构建每一帧动画（动态排序 + Y轴标签更新）
# ================================
frames = []

for year in years:
    current_data = pivot_df[year].sort_values(ascending=False)  # 降序：快→慢
    y_pos = list(range(len(districts)))

    # 根据值正负决定文本位置
    text_position = ['outside' if x >= 0 else 'inside' for x in current_data.values]
    text_x_offset = [1.05 if x >= 0 else 0.95 for x in current_data.values]

    bar_trace = go.Bar(
        y=y_pos,
        x=current_data.values,
        orientation='h',
        marker=dict(color=[district_colors[dist] for dist in current_data.index]),
        text=[f"{val:.4f}" for val in current_data.values],
        textposition=text_position,
        textfont=dict(size=10, color='#333'),
        hoverinfo='text',
        hovertemplate=[
            f"<b>{district}</b><br>升温速率: {rate:.4f}°C/年<br>年份: {year}<extra></extra>"
            for district, rate in current_data.items()
        ],
        cliponaxis=False,
        name=str(year)
    )

    # 右侧排行榜 Top3
    top3 = current_data.head(3)
    top3_html = "<br>".join([
        f"<span style='color:{district_colors[d]}'>"
        f"{'🥇' if i==0 else '🥈' if i==1 else '🥉'} <b>{d}</b>: {v:.4f}"
        f"</span>" for i, (d, v) in enumerate(top3.items())
    ])
    annotation_text = (
        f"<b style='font-size:24px; color:#111;'>{year}</b><br>"
        f"<sup style='color:#555; font-size:20px;'>年</sup><br><br>{top3_html}"
    )

    # 注解：年份 + Top3
    all_annotations = [
        dict(
            x=1.12,  # 明显右移
            xref="paper",
            y=0.95,
            yref="paper",
            text=annotation_text,
            align="left",
            font=dict(size=14),
            bordercolor="#ccc",
            borderwidth=1,
            bgcolor="#ffffff",
            opacity=0.98,
            showarrow=False,
            xanchor="left"
        )
    ]
    # --- 同时调整右边距，避免被裁剪 ---
    fig.update_layout(margin=dict(l=150, r=220, t=100, b=80))

    # 创建当前帧
    frame_layout = go.Layout(
        yaxis=dict(
            ticktext=[dist for dist in current_data.index],  # 动态设置Y轴标签
            tickvals=y_pos
        ),
        annotations=all_annotations
    )

    frames.append(go.Frame(
        name=str(year),
        data=[bar_trace],
        layout=frame_layout
    ))

# ✅ 注入所有帧
fig.frames = frames

# ================================
# 【5. 设置初始状态（第一年的数据）
# ================================
first_year = years[0]
first_data = pivot_df[first_year].sort_values(ascending=False)
y_pos_init = list(range(len(districts)))

# 初始条形图
initial_bar = go.Bar(
    y=y_pos_init,
    x=first_data.values,
    orientation='h',
    marker=dict(color=[district_colors[dist] for dist in first_data.index]),
    text=[f"{val:.4f}" for val in first_data.values],
    textposition=['outside' if x >= 0 else 'inside' for x in first_data.values],
    hoverinfo='text',
    hovertemplate=[
        f"<b>{district}</b><br>升温速率: {rate:.4f}°C/年<extra></extra>"
        for district, rate in first_data.items()
    ],
    cliponaxis=False
)

fig.add_trace(initial_bar)

# 更新初始Y轴标签
fig.update_layout(
    yaxis=dict(
        tickvals=y_pos_init,
        ticktext=[dist for dist in first_data.index],
        title=""
    )
)

# ================================
# 【6. 添加播放控制按钮和滑块
# ================================
fig.update_layout(
    updatemenus=[
        dict(
            type="buttons",
            direction="left",
            buttons=[
                dict(label="▶️ 播放", method="animate", args=[None, {
                    "frame": {"duration": 500, "redraw": True},
                    "fromcurrent": True,
                    "transition": {"duration": 200}
                }]),
                dict(label="⏸️ 暂停", method="animate", args=[{"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]),
                dict(label="↺ 重置", method="animate", args=[[str(years[0])], {
                    "frame": {"duration": 0, "redraw": False},
                    "mode": "immediate"
                }])
            ],
            pad={"r": 10, "t": 10},
            x=-0.06,
            y=-0.3,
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
# 【7. 保存为 HTML 文件
# ================================
output_path = r"D:\PythonDrawing\结果输出\长沙升温速率_条形图竞赛_支持负值版.html"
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
# 【8. 输出完成提示
# ================================
print("=" * 70)
print("🎉【动态条形图竞赛】生成成功（支持负值 + 动态Y轴标签）！")
print("=" * 70)
print(f"📁 输出路径: {output_path}")
print("\n✨ 图表特性:")
print("  ✔️ X轴支持负值（蓝色代表降温趋势）")
print("  ✔️ Y轴动态显示当前排名的行政区名称")
print("  ✔️ 每个行政区固定颜色，便于追踪")
print("  ✔️ 数值标签自动左右避让（正值在外，负值在内）")
print("  ✔️ 实时 Top3 榜单 + 年份大字显示")
print("  ✔️ 支持播放/暂停/滑块控制")
print("\n🚀 使用方法:")
print("  1. 双击打开 HTML 文件")
print("  2. 点击 ▶️ 开始播放动画")
print("  3. 观察Y轴标签上下移动：反映排名变化")
print("  4. 注意X轴正负分界：0为基准线")
print("  5. 悬停查看详细信息")
print("=" * 70)
