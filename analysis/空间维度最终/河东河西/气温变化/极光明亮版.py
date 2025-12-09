import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import matplotlib.patheffects as path_effects
import os

# === 确保输出目录存在 ===
output_dir = r'D:\PythonDrawing\output'
os.makedirs(output_dir, exist_ok=True)

# === 1. 读取数据 ===
rate_df = pd.read_csv(r"D:\PythonDrawing\数据计算\河东河西升温速率.csv")
temp_df = pd.read_csv(r"D:\PythonDrawing\数据计算\河东河西气温.csv")

# 确保年份为整数
temp_df['年份'] = temp_df['年份'].astype(int)
rate_df['年份'] = rate_df['年份'].astype(int)

# 提取河东和河西数据（注意地区字段名是否含“地区”）
hedong_temp = temp_df[temp_df['地区'] == '河东地区'].sort_values('年份')
hexi_temp = temp_df[temp_df['地区'] == '河西地区'].sort_values('年份')

# 计算年度温差作为“波动性”指标（用于宽度）
hedong_temp['波动性'] = hedong_temp['年平均最高气温'] - hedong_temp['年平均最低气温']
hexi_temp['波动性'] = hexi_temp['年平均最高气温'] - hexi_temp['年平均最低气温']

# 极端高温年标记（根据实际数据可调整）
extreme_years = [2003, 2013, 2017, 2022]

# === 2. 设置绘图风格：明亮、专业、OWID风格 ===
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans", "SimHei"],  # 中文字体
    "axes.unicode_minus": False,
    "axes.labelsize": 12,
    "axes.titlesize": 16,
    "axes.titleweight": "bold",
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 11,
    "figure.figsize": (14, 7),
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.1,
})

# 创建画布（白色背景）
fig, ax = plt.subplots(figsize=(14, 7), dpi=150)
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# 自定义颜色映射：OWID风格蓝→红（在白底上更鲜明）
from matplotlib.colors import LinearSegmentedColormap
owid_cmap = LinearSegmentedColormap.from_list("owid_warming_light", [
    "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08519c",
    "#fcbba1", "#fc9272", "#fb6a4a", "#ef3b2c", "#cb181d", "#a50f15"
])

# === 3. 绘制“极光光带”函数（明亮版）===
def draw_aurora_strip(data, color_base, label):
    years = data['年份'].values
    temps = data['年均温'].values
    variability = data['波动性'].values

    # 归一化波动性控制宽度
    width_scale = 0.6
    widths = variability / variability.max() * width_scale

    # 上下边界
    upper = temps + widths / 2
    lower = temps - widths / 2

    # 颜色基于年均温
    norm = plt.Normalize(temps.min() - 0.5, temps.max() + 0.5)
    colors = [owid_cmap(norm(t)) for t in temps]

    # 分段绘制多边形（柔和透明）
    for i in range(len(years) - 1):
        x = [years[i], years[i+1], years[i+1], years[i]]
        y = [lower[i], lower[i+1], upper[i+1], upper[i]]
        poly = Polygon(list(zip(x, y)), facecolor=colors[i], edgecolor='none', alpha=0.6)
        ax.add_patch(poly)

        # 可选：添加极细外轮廓线，增强结构感
        # ax.plot(x[:2], [upper[i], upper[i+1]], color=colors[i], linewidth=0.5, alpha=0.4)
        # ax.plot(x[:2], [lower[i], lower[i+1]], color=colors[i], linewidth=0.5, alpha=0.4)

    # 中心趋势线（更清晰）
    ax.plot(years, temps, color=color_base, linewidth=2.0, alpha=0.9, label=label, solid_capstyle='round')

    # 标记极端年份
    for yr in extreme_years:
        if yr in data['年份'].values:
            temp_val = data[data['年份'] == yr]['年均温'].iloc[0]
            ax.scatter(yr, temp_val, color='white', s=35, zorder=5, edgecolors=color_base, linewidth=1.5)
            txt = ax.text(yr, temp_val + 0.6, str(yr), fontsize=8, color=color_base, ha='center', weight='semibold')
            txt.set_path_effects([path_effects.withStroke(linewidth=1.5, foreground='white', alpha=0.9)])

# === 4. 绘制两条光带 ===
draw_aurora_strip(hedong_temp, '#e6550d', '河东地区')  # 橙红色
draw_aurora_strip(hexi_temp, '#3182bd', '河西地区')   # 深蓝色

# === 5. 图表装饰（明亮风格）===
ymin_all = min(hedong_temp['年均温'].min(), hexi_temp['年均温'].min())
ymax_all = max(hedong_temp['年均温'].max(), hexi_temp['年均温'].max())
ax.set_xlim(1973.5, 2024.5)
ax.set_ylim(ymin_all - 1.2, ymax_all + 1.2)


# 设置中文字体，确保图表能正常显示中文
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号
# 坐标轴设置
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#666666')
ax.spines['bottom'].set_color('#666666')
ax.tick_params(axis='x', colors='#333333', length=4)
ax.tick_params(axis='y', colors='#333333', length=4)

ax.set_xlabel('年份', fontsize=12, color='#333333', labelpad=8)
ax.set_ylabel('年均气温 (°C)', fontsize=12, color='#333333', labelpad=8)

# 添加前25年 / 后25年分界区域
ax.axvspan(1974, 1998.5, color='#f0f0f0', alpha=0.6, zorder=0)  # 浅灰
ax.axvspan(1998.5, 2024, color='#fff5eb', alpha=0.7, zorder=0)  # 暖黄底
ax.axvline(1998.5, color='#999999', linestyle='--', alpha=0.6, linewidth=1)
ax.text(1986, ymax_all + 0.7, '前25年\n(1974–1998)', color='#d62728', fontsize=10, ha='center', alpha=0.8)
ax.text(2008, ymax_all + 0.7, '后25年\n(1999–2024)', color='#1f77b4', fontsize=10, ha='center', alpha=0.8)

# 标题与副标题
ax.set_title('长沙河东与河西地区气温演化趋势（1974–2024）',
             fontsize=16, color='#111111', weight='bold', pad=20)
ax.text(1974, ymax_all + 0.2, '光带宽度表示年度温度波动范围，颜色深浅反映年均温高低',
        fontsize=10, color='#666666', alpha=0.9)

# 图例
legend = ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=False, edgecolor='none', facecolor='#f8f8f8', framealpha=0.9)
for text in legend.get_texts():
    text.set_color("#333333")

# === 6. 保存与显示 ===
plt.tight_layout()
save_path = os.path.join(output_dir, '长沙气候极光图_明亮版.png')
plt.savefig(save_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
plt.show()

print(f"图表已保存至: {save_path}")
