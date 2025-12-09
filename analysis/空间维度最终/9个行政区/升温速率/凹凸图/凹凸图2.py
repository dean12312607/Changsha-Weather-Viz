import pandas as pd
import plotly.graph_objects as go
import os

# ================================
# 【1. 数据读取与预处理】
# ================================

# 读取原始数据文件
df = pd.read_csv(r"D:\PythonDrawing\数据计算\年升温速率.csv")

# 确保关键列为数值型，无效值丢弃
df['升温速率'] = pd.to_numeric(df['升温速率'], errors='coerce')
df = df.dropna(subset=['行政区', '年份', '升温速率'])

# 创建透视表：行=行政区，列=年份，值=升温速率
pivot_df = df.pivot(index='行政区', columns='年份', values='升温速率')

# 获取行政区列表和年份范围
districts = pivot_df.index.tolist()
years = sorted(pivot_df.columns.tolist())

# 补全年份（确保1974–2024连续）
full_years = list(range(min(years), max(years) + 1))
pivot_df = pivot_df.reindex(columns=full_years)

# ================================
# 【2. 使用 ffill() 和 bfill() 替代 fillna(method=...)
# ================================
# 先前向填充，再后向填充，确保无缺失
pivot_df = pivot_df.ffill(axis=1).bfill(axis=1)  # ✅ 推荐的新写法

# ================================
# 【3. 计算每年的排名（降序：升温越快，排名越高）
# ================================
# 升温速率越大 → 排名数字越小（第1名最好）
rank_df = pivot_df.rank(axis=0, method='min', ascending=False)

# ================================
# 【4. 自定义颜色映射（加深版）
# ================================
# 根据平均排名分配颜色：平均排名越靠前（数值小），越红；靠后越蓝
avg_ranks = rank_df.mean(axis=1)
min_rank, max_rank = avg_ranks.min(), avg_ranks.max()

# 归一化到 [0,1]，反转使得“好排名”对应红色
norm_ranks = 1 - (avg_ranks - min_rank) / (max_rank - min_rank + 1e-8)

# 加深颜色（从深蓝 → 深红）
colors_deep = ['#1a4d80', '#3b7fb0', '#5ca6d0', '#e07f6f', '#c44633', '#900020']
n_colors = len(colors_deep)

# 为每个行政区分配固定颜色
district_colors = {
    district: colors_deep[int(x * (n_colors - 1))] for district, x in zip(districts, norm_ranks)
}

# ================================
# 【5. 初始化图形布局
# ================================
fig = go.Figure()

fig.update_layout(
    title=dict(
        text="长沙市各行政区年升温速率排名动态演变<br><sub>1974–2024 年 · 排名轨迹图（仿 Our World in Data 风格）</sub>",
        x=0.02,
        y=0.96,
        xanchor='left',
        yanchor='top',
        font=dict(size=18, color='#222', family="SimHei, Microsoft YaHei, sans-serif")
    ),
    xaxis=dict(
        title="年份",
        range=[full_years[0] - 1, full_years[-1] + 1],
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
        title="排名（1 = 升温最快）",
        range=[len(districts) + 0.5, 0.5],  # 手动设置范围，顶部为1
        tickmode='array',
        tickvals=list(range(1, len(districts) + 1)),
        ticktext=[str(i) for i in range(1, len(districts) + 1)],
        showgrid=True,
        gridcolor='#f0f0f0',
        gridwidth=1,
        linecolor='#bbb',
        linewidth=1,
        mirror=True,
        autorange=False,  # 关闭自动缩放
        # ✅ 正确做法：不要用 autorange_reverse，而是通过 range 控制方向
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
# 【6. 添加背景参考线（完整路径，浅灰色）
# ================================
for district in districts:
    fig.add_trace(go.Scatter(
        x=full_years,
        y=rank_df.loc[district],
        mode='lines',
        line=dict(width=1.2, color='rgba(150,150,100,0.3)'),
        name=district,
        hoverinfo='skip',
        showlegend=False
    ))

# ================================
# 【7. 构建每一帧动画（动态增长的排名轨迹）
# ================================
frames = []

for idx, year in enumerate(full_years):
    frame_data = []

    # 绘制每个行政区从起始年到当前年的排名变化线
    for district in districts:
        partial_years = full_years[:idx + 1]
        partial_ranks = [rank_df.loc[district, y] for y in partial_years]
        color = district_colors[district]

        frame_data.append(go.Scatter(
            x=partial_years,
            y=partial_ranks,
            mode='lines+markers',
            line=dict(width=3, color=color),
            marker=dict(size=8, color='white', line=dict(width=2, color=color)),
            name=district,
            hovertemplate=f"<b>{district}</b><br>年份: {partial_years[-1]}<br>"
                         f"排名: 第{int(partial_ranks[-1])}名<br>"
                         f"升温速率: {pivot_df.loc[district, partial_years[-1]]:.4f}°C/年<extra></extra>"
        ))

    # ================================
    # 右侧排行榜（Top 3）
    # ================================
    current_rates = pivot_df[year]
    top3_series = current_rates.sort_values(ascending=False).head(3)

    top3_html = "<br>".join([
        f"<span style='color:{district_colors[d]}'>"
        f"{'🥇' if i == 0 else '🥈' if i == 1 else '🥉'} <b>{d}</b>: {v:.4f}°C/年"
        f"</span>"
        for i, (d, v) in enumerate(top3_series.items())
    ])

    annotation_text = (
        f"<b style='font-size:24px; color:#111;'>{year}</b><br>"
        f"<sup style='color:#555;'>年</sup><br><br>{top3_html}"
    )

    frame_layout = go.Layout(
        annotations=[
            dict(
                x=1.02, xref="paper", y=0.95, yref="paper",
                text=annotation_text,
                align="left",
                font=dict(size=13),
                bordercolor="#ddd",
                borderwidth=1,
                bgcolor="#fafafa",
                opacity=0.98,
                showarrow=False
            )
        ],
        title=dict(text=f"长沙市各行政区年升温速率排名动态图 - {year}年")
    )

    frames.append(go.Frame(
        data=frame_data,
        layout=frame_layout,
        name=str(year)
    ))

# 注入所有帧
fig.frames = frames

# ================================
# 【8. 设置初始状态（第一年）
# ================================
first_year = full_years[0]
initial_traces = []

for district in districts:
    rnk = rank_df.loc[district, first_year]
    color = district_colors[district]
    initial_traces.append(go.Scatter(
        x=[first_year],
        y=[rnk],
        mode='lines+markers',
        line=dict(width=3, color=color),
        marker=dict(size=8, color='white', line=dict(width=2, color=color)),
        name=district,
        hovertemplate=f"<b>{district}</b><br>年份: {first_year}<br>排名: 第{int(rnk)}名<extra></extra>"
    ))

# 初始排行榜注解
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
# 【9. 添加播放控制按钮和滑块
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
                dict(label="⏸️ 暂停", method="animate", args=[[None], {
                    "frame": {"duration": 0, "redraw": False},
                    "mode": "immediate"
                }]),
                dict(label="↺ 重置", method="animate", args=[[str(full_years[0])], {
                    "frame": {"duration": 0, "redraw": False},
                    "mode": "immediate"
                }])
            ],
            pad={"r": 10, "t": 10},
            x=0.05,
            y=-0.1,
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
            ) for y in full_years
        ]
    )]
)

# ================================
# 【10. 保存为 HTML 文件
# ================================
output_path = r"D:\PythonDrawing\结果输出\长沙升温速率_排名动态图_轨迹版.html"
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
# 【11. 输出完成提示
# ================================
print("=" * 70)
print("🎉【Our World in Data 风格】排名动态轨迹图生成成功！")
print("=" * 70)
print(f"📁 输出路径: {output_path}")
print("\n✨ 图表特性:")
print("  ✔️ Y轴为排名（1 = 升温最快，数值越小越好）")
print("  ✔️ 动态增长折线：逐年延伸，展现排名升降趋势")
print("  ✔️ 深色高对比度配色，清晰可辨")
print("  ✔️ 实时 Top3 榜单（带奖牌图标）")
print("  ✔️ 支持播放/暂停/滑块控制")
print("  ✔️ 适合用于气候变化、区域发展对比分析")
print("\n🚀 使用方法:")
print("  1. 双击打开 HTML 文件")
print("  2. 点击 ▶️ 开始播放动画")
print("  3. 观察线条走势：上升 = 表现变差，下降 = 表现变好")
print("  4. 悬停查看详细信息")
print("  5. 右侧实时显示前三名")
print("=" * 70)
