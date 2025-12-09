import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import matplotlib.patheffects as path_effects

# === 1. 读取数据 ===
rate_df = pd.read_csv(r"D:\PythonDrawing\数据计算\河东河西升温速率.csv")
temp_df = pd.read_csv(r"D:\PythonDrawing\数据计算\河东河西气温.csv")

# 确保年份为整数
temp_df['年份'] = temp_df['年份'].astype(int)
rate_df['年份'] = rate_df['年份'].astype(int)

# 提取河东和河西数据
hedong_temp = temp_df[temp_df['地区'] == '河东地区'].sort_values('年份')
hexi_temp = temp_df[temp_df['地区'] == '河西地区'].sort_values('年份')

# 计算年度温差作为“波动性”指标（用于宽度）
hedong_temp['波动性'] = hedong_temp['年平均最高气温'] - hedong_temp['年平均最低气温']
hexi_temp['波动性'] = hexi_temp['年平均最高气温'] - hexi_temp['年平均最低气温']

# 极端高温年标记（可根据数据调整）
extreme_years = [2003, 2013, 2017, 2022]  # 示例年份，可自定义

# === 2. 设置绘图风格（OWID + 极光感）===
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(16, 8), dpi=200)

# 背景色渐变（底部深蓝到上部暗紫，模拟夜空）
ax.set_facecolor('#00001a')
fig.patch.set_facecolor('#000000')

# 设置中文字体，确保图表能正常显示中文
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

# 自定义颜色映射：模仿OWID的暖化色调（蓝→黄→红）
from matplotlib.colors import LinearSegmentedColormap
owid_cmap = LinearSegmentedColormap.from_list("owid_warming", [
    "#1e497d", "#3b7ea6", "#6baed6", "#9ecae1",
    "#c6dbef", "#fdd0a2", "#fdae6b", "#fd8d3c",
    "#f16913", "#d94801", "#a63603", "#7f2704"
])

# === 3. 绘制“极光光带”函数 ===
def draw_aurora_strip(data, color_base, label):
    years = data['年份'].values
    temps = data['年均温'].values
    variability = data['波动性'].values

    # 归一化波动性控制宽度（放大以便可见）
    width_scale = 0.8
    widths = variability / variability.max() * width_scale

    # 创建上下边界（模拟光带厚度）
    upper = temps + widths / 2
    lower = temps - widths / 2

    # 颜色基于年均温
    norm = plt.Normalize(temps.min() - 0.5, temps.max() + 0.5)
    colors = [owid_cmap(norm(t)) for t in temps]

    # 分段绘制多边形光带
    for i in range(len(years) - 1):
        # 多边形顶点：当前和下一年的上下边界
        x = [years[i], years[i+1], years[i+1], years[i]]
        y = [lower[i], lower[i+1], upper[i+1], upper[i]]
        poly = Polygon(list(zip(x, y)), facecolor=colors[i], edgecolor='none', alpha=0.8)
        ax.add_patch(poly)

        # 添加“辉光”效果：绘制半透明外层
        outer_poly = Polygon(list(zip(x, y)), facecolor=colors[i], edgecolor='none', alpha=0.3, linewidth=0)
        ax.add_patch(outer_poly)

    # 绘制中心线（增强引导）
    ax.plot(years, temps, color=color_base, linewidth=1.2, alpha=0.9, label=label, solid_capstyle='round')

    # 标记极端年份
    for yr in extreme_years:
        if yr in data['年份'].values:
            temp_val = data[data['年份'] == yr]['年均温'].iloc[0]
            ax.scatter(yr, temp_val, color='white', s=30, zorder=5, edgecolors='lightyellow', linewidth=1.2)
            # 添加发光文字（使用描边模拟光晕）
            txt = ax.text(yr, temp_val + 0.8, str(yr), fontsize=8, color='w', ha='center', weight='bold')
            txt.set_path_effects([path_effects.withStroke(linewidth=2, foreground=color_base, alpha=0.8)])

# === 4. 绘制两条光带 ===
draw_aurora_strip(hedong_temp, '#ffaa00', '河东地区')
draw_aurora_strip(hexi_temp, '#00aaff', '河西地区')

# === 5. 图表装饰 ===
ax.set_xlim(1973.5, 2024.5)
ymin_all = min(hedong_temp['年均温'].min(), hexi_temp['年均温'].min())
ymax_all = max(hedong_temp['年均温'].max(), hexi_temp['年均温'].max())
ax.set_ylim(ymin_all - 1.5, ymax_all + 1.5)

# 坐标轴样式
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.spines['bottom'].set_edgecolor('#555555')
ax.tick_params(axis='x', colors='#cccccc', length=4, labelsize=10)
ax.tick_params(axis='y', colors='#cccccc', length=4, labelsize=10)

ax.set_xlabel('年份', fontsize=12, color='#dddddd', labelpad=10)
ax.set_ylabel('年均气温 (°C)', fontsize=12, color='#dddddd', labelpad=10)

# 添加前25年 / 后25年分界
ax.axvspan(1974, 1998.5, color='#003366', alpha=0.15, zorder=0)
ax.axvspan(1998.5, 2024, color='#660000', alpha=0.10, zorder=0)
ax.axvline(1998.5, color='#ffffff', linestyle='--', alpha=0.4, linewidth=1)
ax.text(1986, ymax_all + 0.6, '前25年 (1974–1998)', color='#88ccff', fontsize=10, alpha=0.9)
ax.text(2008, ymax_all + 0.6, '后25年 (1999–2024)', color='#ff9966', fontsize=10, alpha=0.9)

# 标题与副标题
ax.set_title('长沙河东与河西地区气候极光图\n1974–2024年气温演化趋势',
             fontsize=16, color='white', weight='bold', pad=20)


# 图例
legend = ax.legend(loc='upper left', frameon=False, fontsize=11)
for text in legend.get_texts():
    text.set_color("#dddddd")

# === 6. 保存与显示 ===
plt.tight_layout()
plt.savefig(r'D:\PythonDrawing\output\长沙气候极光图.png', dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.show()
