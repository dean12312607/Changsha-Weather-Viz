import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

# === 1. 设置输出路径并创建文件夹 ===
output_dir = r'D:\PythonDrawing\output'
os.makedirs(output_dir, exist_ok=True)

# === 2. 读取气温数据 ===
temp_df = pd.read_csv(r"D:\PythonDrawing\数据计算\河东河西气温.csv")
temp_df['年份'] = temp_df['年份'].astype(int)  # 确保年份为整数

# === 3. 分别提取河东和河西的数据，并按年份排序 ===
hedong_temp = temp_df[temp_df['地区'] == '河东地区'].sort_values('年份')
hexi_temp = temp_df[temp_df['地区'] == '河西地区'].sort_values('年份')

# === 4. 计算“波动性”作为光带宽度依据（年度温差）===
hedong_temp['波动性'] = hedong_temp['年平均最高气温'] - hedong_temp['年平均最低气温']
hexi_temp['波动性'] = hexi_temp['年平均最高气温'] - hexi_temp['年平均最低气温']

# === 5. 定义极端高温年 ===
extreme_years = [1998,2004,2007, 2013, 2021]

# === 6. 定义固定颜色（不再随温度变化）===
color_hedong = '#e6550d'  # 橙红
color_hexi = '#3182bd'    # 深蓝

# === 7. 计算 y 轴范围 ===
ymin_all = min(hedong_temp['年均温'].min(), hexi_temp['年均温'].min())
ymax_all = max(hedong_temp['年均温'].max(), hexi_temp['年均温'].max())

# === 8. 创建图形对象 ===
fig = go.Figure()

# === 9. 首先：添加背景分段区域（必须最先添加，才能在底层）===
fig.update_layout(
    shapes=[
        # 前25年背景（浅灰）
        dict(type="rect", xref="x", yref="paper",
             x0=1974, x1=1998.5, y0=0, y1=1,
             fillcolor="#f0f0f0", opacity=0.3, line_width=0),
        # 后25年背景（暖黄）
        dict(type="rect", xref="x", yref="paper",
             x0=1998.5, x1=2024, y0=0, y1=1,
             fillcolor="#fff5eb", opacity=0.3, line_width=0),
        # 分界虚线
        dict(type="line", xref="x", yref="paper",
             x0=1998.5, x1=1998.5, y0=0, y1=1,
             line=dict(color="#999999", width=1.5, dash="dash"))
    ]
)

# === 10. 定义函数：添加“极光光带”（现在不需要 layer 参数）===
def add_aurora_band(data, color_line, label):
    years = data['年份'].values
    temps = data['年均温'].values
    variability = data['波动性'].values
    width_scale = 0.6
    widths = variability / variability.max() * width_scale

    upper = temps + widths / 2
    lower = temps - widths / 2

    # === 添加填充区域（光带）→ 自动在背景之上，因为后添加 ===
    fig.add_trace(go.Scatter(
        x=np.concatenate([years, years[::-1]]),
        y=np.concatenate([upper, lower[::-1]]),
        fill='toself',
        fillcolor=color_line,
        line=dict(width=0),           # 不显示边框
        mode='lines',
        hoverinfo='skip',
        showlegend=False,
        opacity=0.4                     # 半透明，但足够清晰
        # 注意：这里不再使用 layer='above' → 错误用法
    ))

    # === 添加中心趋势线（更粗、更明显）===
    hover_text = [
        f"年份: {row['年份']}<br>"
        f"年均温: {row['年均温']:.2f}°C<br>"
        f"年最高温: {row['年平均最高气温']:.2f}°C<br>"
        f"年最低温: {row['年平均最低气温']:.2f}°C<br>"
        f"年度温差: {row['波动性']:.2f}°C"
        for _, row in data.iterrows()
    ]

    fig.add_trace(go.Scatter(
        x=years,
        y=temps,
        mode='lines+markers',
        name=label,
        line=dict(color=color_line, width=3.0),     # 加粗线条
        marker=dict(size=6, opacity=0.9),
        hovertemplate='%{text}<extra></extra>',
        text=hover_text,
        showlegend=True
    ))

# === 11. 绘制两条光带（后于背景添加 → 自然在上层）===
add_aurora_band(hedong_temp, color_hedong, '河东地区')
add_aurora_band(hexi_temp, color_hexi, '河西地区')

# === 12. 标记极端高温年（最后添加 → 最顶层）===
for yr in extreme_years:
    for data, color in [(hedong_temp, color_hedong), (hexi_temp, color_hexi)]:
        if yr in data['年份'].values:
            row = data[data['年份'] == yr].iloc[0]
            fig.add_trace(go.Scatter(
                x=[yr],
                y=[row['年均温']],
                mode='markers+text',
                marker=dict(size=16, color='white', line=dict(color=color, width=3)),
                text=[str(yr)],
                textposition="top center",
                textfont=dict(size=16, color=color, weight='bold'),
                hovertemplate=f"🔥 极端高温年: {yr}<br>年均温: {row['年均温']:.2f}°C<br>地区: {row['地区']}<extra></extra>",
                showlegend=False,
                opacity=1.0
            ))

# === 13. 设置整体布局（标题、坐标轴等）===
fig.update_layout(
    title=dict(
        text="长沙河东与河西地区气温演化趋势（1974–2024）<br><sub>光带宽度表示年度温度波动范围</sub>",
        font=dict(size=24, color='black', family="SimHei"),
        x=0.05,
        xanchor='left',
        y=0.95
    ),
    xaxis=dict(
        title="年份",
        range=[1973.5, 2024.5],
        dtick=5,
        gridcolor='#cccccc',
        gridwidth=0.5,
        showline=True,
        linewidth=1,
        linecolor='#666666',
        tickfont=dict(size=20, color='#333333')
    ),
    yaxis=dict(
        title="年均气温 (°C)",
        range=[ymin_all - 1.2, ymax_all + 1.2],
        gridcolor='#dddddd',
        gridwidth=0.8,
        tickfont=dict(size=18, color='#333333')
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="SimHei", size=12),
    hovermode="x unified",
    legend=dict(
        orientation="h",
        x=0.02, y=0.98,
        xanchor="left", yanchor="top",
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="lightgray",
        borderwidth=1,
        font=dict(size=13)
    ),
    margin=dict(l=70, r=40, t=120, b=80),
    annotations=[
        dict(x=1986, y=ymax_all + 0.7, text="前25年<br>(1974–1998)",
             font=dict(size=20, color='#d62728'), xanchor='center', showarrow=False),
        dict(x=2008, y=ymax_all + 0.7, text="后25年<br>(1999–2024)",
             font=dict(size=20, color='#1f77b4'), xanchor='center', showarrow=False),
    ]
)

# === 14. 保存为交互式 HTML 文件 ===
html_path = os.path.join(output_dir, "长沙气候极光图_交互式_高清版.html")
fig.write_html(html_path, include_plotlyjs='cdn', full_html=True)
print(f"✅ 交互式图表已保存至：{html_path}")

