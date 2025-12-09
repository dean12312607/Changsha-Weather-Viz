import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import matplotlib.patheffects as path_effects
import os

# === 1. 设置路径与输出目录 ===
data_temp_path = r"D:\PythonDrawing\数据计算\河东河西气温.csv"
data_rate_path = r"D:\PythonDrawing\数据计算\河东河西升温速率.csv"
output_dir = r"D:\PythonDrawing\output"
os.makedirs(output_dir, exist_ok=True)

# === 2. 读取并处理气温数据 ===
df_temp = pd.read_csv(data_temp_path)
df_temp['年份'] = df_temp['年份'].astype(int)

# 检查地区名称（兼容 '河东' 或 '河东地区'）
print("📍 地区字段唯一值:", df_temp['地区'].unique())
region_map = {'河东地区': '河东', '河西地区': '河西'}
if '地区' in df_temp.columns:
    df_temp['地区'] = df_temp['地区'].replace(region_map)

# 提取河东和河西
hedong = df_temp[df_temp['地区'] == '河东'].set_index('年份')['年均温']
hexi = df_temp[df_temp['地区'] == '河西'].set_index('年份')['年均温']

# === 3. 按每5年分组，计算各时段平均温度 ===
def get_5year_blocks(series):
    """将时间序列按5年分块，返回每个块的起止年和平均温度"""
    blocks = []
    for start in range(1974, 2025, 5):  # 1974–1978, ..., 2020–2024
        end = start + 4
        mask = series.index.isin(range(start, end + 1))
        if mask.sum() > 0:
            avg_temp = series[mask].mean()
            blocks.append({
                'start': start,
                'end': end,
                'mid': start + 2,  # 中心点用于绘图
                'avg_temp': avg_temp,
                'period': f"{start}–{end}"
            })
    return pd.DataFrame(blocks)

hedong_blocks = get_5year_blocks(hedong)
hexi_blocks = get_5year_blocks(hexi)

# 统一所有温度范围
all_temps = list(hedong_blocks['avg_temp']) + list(hexi_blocks['avg_temp'])
temp_min, temp_max = min(all_temps), max(all_temps)

# === 4. 设置绘图风格（OWID 风格）===
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["SimHei", "Arial", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.figsize": (14, 7),
    "figure.dpi": 150,
    "axes.labelsize": 11,
    "axes.titlesize": 16,
    "axes.titleweight": "bold",
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
})

fig, ax = plt.subplots(figsize=(14, 7), dpi=150)
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# === 5. 自定义颜色映射（前冷后暖）===
def get_block_color(year):
    if year <= 1998:  # 前25年
        return '#9ecae1'  # 浅蓝
    else:             # 后25年
        return '#cb181d'  # 红

# === 6. 绘制“台阶 + 斜坡”图 ===
def plot_staircase(data, color_base, label):
    x_centers = data['mid'].values
    temps = data['avg_temp'].values
    periods_start = data['start'].values

    for i in range(len(data) - 1):
        x1, x2 = periods_start[i], periods_start[i+1]
        t1, t2 = temps[i], temps[i+1]

        # 当前台阶颜色
        color1 = get_block_color(x1)
        color2 = get_block_color(x2)

        # 绘制当前台阶（矩形）
        rect_x = [x1, x2, x2, x1]
        rect_y = [t1, t1, t2, t2]  # 错误：应为水平矩形！

        # ✅ 正确绘制水平台阶
        ax.add_patch(Polygon([
            (x1, t1), (x2, t1), (x2, t1), (x1, t1)
        ], closed=False, facecolor=color1, edgecolor='none', alpha=0.8))

        # 绘制从当前到下一台阶的“斜坡”（梯形）
        ramp = Polygon([
            (x2, t1),           # 右下
            (x2 + 5, t1),       # 右下延伸
            (x2 + 5, t2),       # 右上延伸
            (x2, t2)            # 右上
        ], closed=True, facecolor=color1, edgecolor='none', alpha=0.6)
        ax.add_patch(ramp)

        # 绘制水平台阶线
        ax.hlines(y=t1, xmin=x1, xmax=x2, colors=color_base, linewidth=3.5, alpha=0.9)

        # 绘制斜坡线（视觉连接）
        ax.plot([x2, x2 + 5], [t1, t2], color=color_base, linewidth=2.0, alpha=0.7)

    # 最后一个台阶
    last = data.iloc[-1]
    ax.hlines(y=last['avg_temp'], xmin=last['start'], xmax=last['end'],
              colors=color_base, linewidth=3.5, alpha=0.9)

# 重写：更清晰的阶梯函数
def plot_staircase_simple(data, color_line, label):
    x = data['start'].values
    y = data['avg_temp'].values
    periods = data['period'].values

    for i in range(len(x)):
        start = x[i]
        end = start + 5
        color_fill = get_block_color(start)

        # 绘制矩形台阶
        rect = plt.Rectangle((start, y[i]), 5, 0,
                             facecolor=color_fill, edgecolor='none', alpha=0.6)
        ax.add_patch(rect)

        # 水平线（主线条）
        ax.hlines(y=y[i], xmin=start, xmax=end,
                  colors=color_line, linewidth=3.0, alpha=0.95)

        # 标注温度值
        ax.text(start + 2.5, y[i] + 0.08, f"{y[i]:.2f}",
                ha='center', va='bottom', fontsize=8, color=color_line, alpha=0.9)

        # 标注时段
        if i % 2 == 0:  # 减少拥挤
            ax.text(start + 2.5, y[i] - 0.2, periods[i],
                    ha='center', va='top', fontsize=7, color='#555555', alpha=0.7)

    # 连接台阶之间画斜线（表示趋势）
    for i in range(len(x) - 1):
        x1, x2 = x[i] + 5, x[i+1]
        y1, y2 = y[i], y[i+1]
        ax.plot([x1, x2], [y1, y2], color=color_line, linewidth=1.5, alpha=0.6, linestyle='-')

# === 绘制两条阶梯 ===
plot_staircase_simple(hedong_blocks, '#e6550d', '河东地区')
plot_staircase_simple(hexi_blocks, '#3182bd', '河西地区')

# === 7. 添加重大事件标注 ===
events = [
    (1982, temp_min - 0.2, "1982-83 强厄尔尼诺"),
    (1998, temp_min - 0.2, "1998 洪水"),
    (2003, temp_min - 0.2, "2003 极端高温"),
    (2013, temp_min - 0.2, "2013 长沙暴雨"),
    (2022, temp_min - 0.2, "2022 极端干旱")
]

for x, y, text in events:
    if x in range(1974, 2025):
        ax.scatter(x, y, s=20, color='red', marker='^', zorder=5)
        ax.text(x, y - 0.15, text, fontsize=8, color='red',
                ha='center', va='top', weight='semibold',
                path_effects=[path_effects.withStroke(linewidth=2, foreground='white', alpha=0.8)])

# === 8. 图表美化 ===
ax.set_xlim(1973, 2025)
ax.set_ylim(temp_min - 0.8, temp_max + 0.3)

# 坐标轴设置
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#666666')
ax.spines['bottom'].set_color('#666666')
ax.tick_params(axis='x', colors='#333333', length=4)
ax.tick_params(axis='y', colors='#333333', length=4)

ax.set_xlabel('年份', fontsize=12, color='#333333', labelpad=8)
ax.set_ylabel('5年平均年均温 (°C)', fontsize=12, color='#333333', labelpad=8)

# 背景网格
ax.grid(axis='y', color='#dddddd', linewidth=0.5, alpha=0.4, zorder=0)

# 分界线：前25年 / 后25年
ax.axvline(1998.5, color='#999999', linestyle='--', linewidth=1.2, alpha=0.6)
ax.text(1986, temp_max + 0.1, '前25年', color='#3182bd', ha='center', fontsize=10)
ax.text(2008, temp_max + 0.1, '后25年', color='#cb181d', ha='center', fontsize=10)

# 标题
ax.set_title('长沙河东与河西地区气候阶梯图\n1974–2024年五年度气温演化趋势',
             fontsize=16, color='#111111', weight='bold', pad=20)

# 图例
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], color='#e6550d', lw=3, label='河东地区'),
    Line2D([0], [0], color='#3182bd', lw=3, label='河西地区'),
    Line2D([0], [0], color='red', marker='^', lw=0, markersize=6, label='重大气候事件')
]
ax.legend(handles=legend_elements, loc='upper left', frameon=False, fontsize=10)

# === 9. 保存与显示 ===
plt.tight_layout()
save_path = os.path.join(output_dir, '长沙气候阶梯图.png')
plt.savefig(save_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
plt.show()

print(f"✅ 气候阶梯图已保存至：{save_path}")
