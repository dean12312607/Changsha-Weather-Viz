import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# === 1. 设置路径与输出目录 ===
data_temp_path = r"D:\PythonDrawing\数据计算\河东河西气温.csv"
output_dir = r"D:\PythonDrawing\output"
os.makedirs(output_dir, exist_ok=True)  # 如果 output 文件夹不存在，则创建

# === 2. 读取气温数据并处理地区字段 ===
df_temp = pd.read_csv(data_temp_path)
df_temp['年份'] = df_temp['年份'].astype(int)  # 确保年份是整数类型

# 打印地区字段值，帮助识别真实名称
print("📍 数据中‘地区’列的唯一值:", df_temp['地区'].unique())

# 兼容不同命名方式：如 '河东地区' → '河东'
region_map = {'河东地区': '河东', '河西地区': '河西'}
if '地区' in df_temp.columns:
    df_temp['地区'] = df_temp['地区'].replace(region_map)

# === 3. 提取河东和河西的“年均温”数据 ===
hedong = df_temp[df_temp['地区'] == '河东'][['年份', '年均温']].set_index('年份').sort_index()
hexi = df_temp[df_temp['地区'] == '河西'][['年份', '年均温']].set_index('年份').sort_index()

# 检查是否成功提取数据
if hedong.empty:
    raise ValueError("❌ 未找到‘河东’的数据，请检查地区字段名是否匹配！")
if hexi.empty:
    raise ValueError("❌ 未找到‘河西’的数据，请检查地区字段名是否匹配！")

# === 4. 按每5年分组，计算各时段平均温度 ===
def get_5year_blocks(series):
    """
    将时间序列按5年分块，返回每个时间段的起止年和平均温度
    :param series: 年均温 Series (index=年份, value=温度)
    :return: DataFrame 包含 start, end, avg_temp, period
    """
    blocks = []
    for start in range(1974, 2025, 5):  # 从1974开始，每5年一段
        end = start + 4
        mask = series.index.isin(range(start, end + 1))  # 筛选该时间段内的年份
        if mask.sum() > 0:
            avg_temp = series[mask].mean()  # 计算平均温度
            blocks.append({
                'start': start,
                'end': end,
                'mid': start + 2,          # 中心点用于标注
                'avg_temp': round(avg_temp, 2),
                'period': f"{start}–{end}"
            })
    return pd.DataFrame(blocks)

# 分别生成河东和河西的5年块数据
hedong_blocks = get_5year_blocks(hedong['年均温'])
hexi_blocks = get_5year_blocks(hexi['年均温'])

# 合并所有温度值以确定Y轴范围
all_temps = list(hedong_blocks['avg_temp']) + list(hexi_blocks['avg_temp'])
temp_min, temp_max = min(all_temps), max(all_temps)

# === 5. 自定义颜色函数：前25年冷色，后25年暖色 ===
def get_color(year):
    """
    根据年份判断属于前25年还是后25年，返回对应颜色
    """
    if year <= 1998:
        return '#9ecae1'  # OWID 浅蓝（前阶段）
    else:
        return '#cb181d'  # OWID 红（后阶段）

# === 6. 创建 Plotly 图形对象（支持多子图结构）===
fig = go.Figure()

# === 7. 定义函数：绘制阶梯图（水平线 + 斜坡连接）===
def add_staircase_trace(data, color_line, label):
    """
    添加一条阶梯趋势线
    :param data: 5年块数据 DataFrame
    :param color_line: 线条主色
    :param label: 图例标签
    """
    x = data['start'].values      # 起始年份 [1974, 1979, ...]
    y = data['avg_temp'].values   # 对应平均温度
    periods = data['period'].values

    # 存储所有x/y坐标用于连线
    staircase_x = []
    staircase_y = []

    for i in range(len(x)):
        start = x[i]
        end = start + 5
        t = y[i]

        # 添加当前台阶的两个点（起点和终点）
        staircase_x.extend([start, end])
        staircase_y.extend([t, t])

        # 添加悬停文本
        hover_text = f"时段: {periods[i]}<br>平均年均温: {t:.2f}°C"

        # 绘制单个台阶（作为独立 trace 可悬停）
        fig.add_trace(go.Scatter(
            x=[start, end],
            y=[t, t],
            mode='lines',
            line=dict(color=color_line, width=6,shape='hvh'),
            name=label,
            showlegend=False,  # 不重复显示图例
            hoverinfo='text',
            text=hover_text,
            hoverlabel=dict(bgcolor='white', font_size=12, font_family="SimHei"),
            legendgroup=label  # 归入同一图例组
        ))

        # 在台阶中间标注温度值
        fig.add_trace(go.Scatter(
            x=[start + 2.5],
            y=[t + 0.05],
            mode='text',
            text=[f"{t:.2f}"],
            textfont=dict(size=18, color=color_line),
            showlegend=False,
            hoverinfo='skip'
        ))

    # 绘制连接斜坡（表示升温趋势）
    for i in range(len(x) - 1):
        x1, x2 = x[i] + 5, x[i+1]  # 连接点：前一段结束到下一段开始
        y1, y2 = y[i], y[i+1]
        fig.add_trace(go.Scatter(
            x=[x1, x2],
            y=[y1, y2],
            mode='lines',
            line=dict(color=color_line, width=1.5, dash='dot'),
            showlegend=False,
            hoverinfo='skip'
        ))

# === 8. 绘制河东与河西的阶梯线 ===
add_staircase_trace(hedong_blocks, '#e6550d', '河东地区')  # 橙红
add_staircase_trace(hexi_blocks, '#3182bd', '河西地区')    # 深蓝

# === 9. 添加背景着色：前25年 vs 后25年 ===
fig.update_layout(
    shapes=[
        # 前25年背景（浅蓝灰）
        dict(type="rect", xref="x", yref="paper",
             x0=1974, x1=1998.5, y0=0, y1=1,
             fillcolor="#f0f8ff", opacity=0.3, line_width=0),
        # 后25年背景（暖黄红）
        dict(type="rect", xref="x", yref="paper",
             x0=1998.5, x1=2024, y0=0, y1=1,
             fillcolor="#fff5ee", opacity=0.3, line_width=0),
        # 分界虚线
        dict(type="line", xref="x", yref="paper",
             x0=1998.5, x1=1998.5, y0=0, y1=1,
             line=dict(color="#999999", width=1.5, dash="dash"))
    ]
)

# === 10. 添加重大气候事件标注 ===
events = [
    (1982, temp_min - 0.3, "1982-83 强厄尔尼诺"),
    (1998, temp_min - 0.3, "1998 长江洪水"),
    (2003, temp_min - 0.3, "2003 极端高温"),
    (2013, temp_min - 0.3, "2013 长沙暴雨"),
    (2022, temp_min - 0.3, "2022 极端干旱")
]

for x, y, text in events:
    if 1974 <= x <= 2024:
        fig.add_trace(go.Scatter(
            x=[x],
            y=[y],
            mode='markers+text',
            marker=dict(size=16, color='red', symbol='triangle-up'),
            text=[text],
            textposition="bottom center",
            textfont=dict(size=18, color='red'),
            hovertemplate=f"<b>事件:</b> {text}<extra></extra>",
            showlegend=False,
            name="重大事件"
        ))

# === 11. 设置整体布局（标题、坐标轴、图例等）===
fig.update_layout(
    title=dict(
        text="长沙河东与河西地区气候阶梯图<br><sub>1974–2024年五年度气温演化趋势</sub>",
        font=dict(size=26, color='black', family="SimHei"),
        x=0.05,
        y=0.95,
        xanchor='left'
    ),
    xaxis=dict(
        title="年份",
        range=[1973.5, 2024.5],
        tickmode='linear',
        dtick=5,
        gridcolor='#dddddd',
        gridwidth=0.5,
        zeroline=False,
        tickfont=dict(size=20, color='#333333')
    ),
    yaxis=dict(
        title="5年平均年均温 (°C)",
        range=[temp_min - 0.6, temp_max + 0.3],
        gridcolor='#eeeeee',
        gridwidth=0.8,
        tickfont=dict(size=18, color='#333333')
    ),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="SimHei", size=12),
    hovermode="closest",  # 最近点悬停
    legend=dict(
        orientation="h",
        x=0.02,
        y=0.98,
        xanchor="left",
        yanchor="top",
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="lightgray",
        borderwidth=1,
        font=dict(size=12)
    ),
    margin=dict(l=70, r=30, t=120, b=80)
)

# === 12. 添加顶部文字标注：前25年 / 后25年 ===
fig.add_annotation(
    x=1986, y=temp_max + 0.15,
    text="前25年",
    showarrow=False,
    font=dict(size=24, color='#3182bd'),
    xanchor='center'
)
fig.add_annotation(
    x=2008, y=temp_max + 0.15,
    text="后25年",
    showarrow=False,
    font=dict(size=24, color='#cb181d'),
    xanchor='center'
)

# === 13. 保存为交互式 HTML 文件 ===
html_path = os.path.join(output_dir, "长沙气候阶梯图_交互式.html")
fig.write_html(
    html_path,
    include_plotlyjs='cdn',      # 使用在线 CDN 加载 JS，文件更小
    full_html=True,
    auto_open=False              # 不自动打开浏览器（可改为 True）
)
print(f"✅ 交互式气候阶梯图已保存至：{html_path}")

# === 14. （可选）导出为 PNG 静态预览图 ===
try:
    png_path = os.path.join(output_dir, "长沙气候阶梯图_交互式预览.png")
    fig.write_image(png_path, width=1400, height=800, scale=2)
    print(f"📊 静态预览图已保存：{png_path}")
except Exception as e:
    print(f"⚠️ 无法导出PNG：{e}（建议运行 'pip install kaleido'）")

