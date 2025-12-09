import pandas as pd
import plotly.graph_objects as go
import numpy as np
import os

# -----------------------------
# 1. 设置路径和数据
# -----------------------------
file_path = r"D:\PythonDrawing\数据计算\行政区气温情况.csv"
output_html = r"D:\PythonDrawing\长沙各区气温变化斜率图.html"

# 加载数据
df = pd.read_csv(file_path)
df.columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']
df = df.sort_values(['行政区', '年份']).reset_index(drop=True)

# 获取唯一值
districts = sorted(df['行政区'].unique())
all_years = sorted(df['年份'].unique())
start_year = all_years[0]
end_year = all_years[-1]

# -----------------------------
# 2. 提取每区首尾年的年均温
# -----------------------------
slope_data = []
for district in districts:
    data = df[df['行政区'] == district]

    start_temp = data[data['年份'] == start_year]['年均温'].values
    end_temp = data[data['年份'] == end_year]['年均温'].values

    if len(start_temp) == 0 or len(end_temp) == 0:
        continue

    slope_data.append({
        '行政区': district,
        '起始气温': float(start_temp[0]),
        '结束气温': float(end_temp[0]),
        '变化': float(end_temp[0] - start_temp[0])
    })

slope_df = pd.DataFrame(slope_data)

# 按「气温变化」升序排序（冷→热）
slope_df = slope_df.sort_values('变化').reset_index(drop=True)

# -----------------------------
# 3. 自动生成红-蓝渐变色（Our World in Data 风格）
# -----------------------------
n = len(slope_df)
colors = []

for i in range(n):
    norm = i / (n - 1) if n > 1 else 0.5
    # 蓝 (#4B88A2) → 红 (#E04351)
    r = int((1 - norm) * 0x4B + norm * 0xE0)
    g = int((1 - norm) * 0x88 + norm * 0x43)
    b = int((1 - norm) * 0xA2 + norm * 0x51)
    color_hex = f"#{r:02X}{g:02X}{b:02X}"
    colors.append(color_hex)

slope_df['颜色'] = colors

# -----------------------------
# 4. 添加轻微 jitter（防线条重叠）
# -----------------------------
# 对终点 Y 值做微小偏移，避免完全重合
np.random.seed(42)  # 固定随机种子保证可复现
jitter_strength = (slope_df['结束气温'].max() - slope_df['结束气温'].min()) * 0.02  # 动态范围的 2%
jitters = np.linspace(-jitter_strength, jitter_strength, n)  # 均匀分布偏移
slope_df['结束气温_jittered'] = slope_df['结束气温'] + jitters

# -----------------------------
# 5. 创建图形（仅画线，不加文本标签）
# -----------------------------
fig = go.Figure()

for _, row in slope_df.iterrows():
    fig.add_trace(go.Scatter(
        x=[start_year, end_year],
        y=[row['起始气温'], row['结束气温_jittered']],  # 使用扰动后的Y值
        mode='lines+markers',
        name=row['行政区'],
        line=dict(width=3.5, color=row['颜色']),
        marker=dict(size=7, symbol='circle', line=dict(width=1.2, color='white')),
        hovertemplate=(
                '<b>%{meta[0]}</b><br>' +
                '%{x} 年气温: %{y:.2f}°C<br>' +
                '气温变化: %{meta[1]:+.2f}°C' +
                '<extra></extra>'
        ),
        meta=[row['行政区'], row['变化']],
        showlegend=False
    ))

# -----------------------------
# 6. 布局设置（大幅右移，为图例留空间）
# -----------------------------
# 图表主体宽度控制
plot_width_ratio = 0.6  # 主图占60%，右边40%给图例

fig.update_layout(
    title={
        'text': f"长沙市 {len(districts)} 个行政区 ({start_year} → {end_year})<br>年均温变化趋势",
        'x': 0.01,
        'y': 0.98,
        'xanchor': 'left',
        'yanchor': 'top',
        'font': {'size': 18}
    },
    xaxis=dict(
        title=None,
        tickmode='array',
        tickvals=[start_year, end_year],
        ticktext=[str(start_year), str(end_year)],
        range=[start_year - 0.6, end_year + 0.6],
        showgrid=False,
        zeroline=False,
        ticks='outside',
        ticklen=6,
        fixedrange=True
    ),
    yaxis=dict(
        title="年均气温 (°C)",
        showgrid=True,
        gridwidth=1,
        griddash='dot',
        gridcolor='#ccc',
        zeroline=False,
        tickfont=dict(size=12),
        fixedrange=True
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="SimHei, Microsoft YaHei, Arial, sans-serif", size=13),
    margin=dict(l=60, r=200, t=100, b=60),  # 大量右侧留白用于图例
    showlegend=False,
    hovermode="closest"
)

# -----------------------------
# 7. 手动添加独立垂直图例（右侧列表式）
# -----------------------------
legend_x_start = 1.02  # 相对于整个 figure 宽度
legend_y_start = 0.95  # 顶部开始
dy = 0.9 / (n + 1)  # 垂直间距（动态计算）

for i, (_, row) in enumerate(slope_df.iterrows()):
    y_pos = legend_y_start - i * dy

    # 添加彩色小方块（图例符号）
    fig.add_shape(
        type='rect',
        x0=legend_x_start,
        y0=y_pos - 0.02,
        x1=legend_x_start + 0.03,
        y1=y_pos + 0.02,
        fillcolor=row['颜色'],
        line_color=row['颜色'],
        xref='paper',
        yref='paper'
    )

    # 添加文字标签
    fig.add_annotation(
        x=legend_x_start + 0.05,
        y=y_pos,
        text=f"{row['行政区']} (+{row['变化']:.2f}°C)",
        showarrow=False,
        xref='paper',
        yref='paper',
        xanchor='left',
        yanchor='middle',
        font=dict(size=12, color='black'),
        align='left'
    )

# -----------------------------
# 8. 导出为独立 HTML 文件
# -----------------------------
fig.write_html(
    output_html,
    config={'displayModeBar': False},
    include_plotlyjs='cdn',
    auto_open=True
)

print(f"✅ 成功生成斜率图：{os.path.abspath(output_html)}")
print("📌 已优化：独立垂直图例 + 防遮挡 jitter + 大间距排版！")
