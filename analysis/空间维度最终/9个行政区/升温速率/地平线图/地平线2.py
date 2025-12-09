import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

# 设置中文字体和绘图风格
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
df = pd.read_csv(r"D:\PythonDrawing\数据计算\年升温速率.csv")

# 确保数据格式正确
df['升温速率'] = pd.to_numeric(df['升温速率'], errors='coerce')

# 创建数据透视表
pivot_df = df.pivot(index='行政区', columns='年份', values='升温速率')

# 获取唯一的行政区和年份
districts = pivot_df.index.tolist()
years = pivot_df.columns.tolist()

# 计算每个行政区相对于所有行政区平均值的偏差
global_mean = df['升温速率'].mean()
deviations = pivot_df.copy()

# 创建自定义颜色映射（6种颜色）
colors = ['#2166ac',  # 深蓝
          '#67a9cf',  # 中蓝
          '#d1e5f0',  # 浅蓝
          '#fddbc7',  # 浅红
          '#ef8a62',  # 中红
          '#b2182b']  # 深红

# 创建两个独立的颜色映射：一个用于负值，一个用于正值
neg_colors = colors[:3]  # 蓝色系
pos_colors = colors[3:]  # 红色系

neg_cmap = LinearSegmentedColormap.from_list('neg_cmap', neg_colors, N=100)
pos_cmap = LinearSegmentedColormap.from_list('pos_cmap', pos_colors, N=100)

# 确定颜色分段的阈值
# 我们将数据分成6个波段：3个负值波段，3个正值波段
max_neg = deviations.values.min()
max_pos = deviations.values.max()

# 创建6个等间距的阈值
thresholds = np.linspace(min(max_neg, -0.1), max(max_pos, 0.1), 7)

# 创建图形
fig, ax = plt.subplots(figsize=(20, 12), dpi=150)

# 地平线图参数
num_bands = 3  # 正负各3个波段
row_height = 0.8  # 每个行政区的总高度
band_height = row_height / num_bands  # 每个波段的高度

# 绘制每个行政区
for i, district in enumerate(districts):
    data = deviations.loc[district].values
    y_base = len(districts) - i - 1  # 从顶部开始

    # 绘制负值部分（蓝色）
    neg_data = np.minimum(data, 0)
    if np.any(neg_data < 0):
        # 将负值转换为正数并归一化到[0, num_bands]
        neg_abs = np.abs(neg_data)
        neg_max = np.max(neg_abs)
        if neg_max > 0:
            neg_normalized = (neg_abs / neg_max) * num_bands
        else:
            neg_normalized = np.zeros_like(neg_abs)

        # 绘制每个波段
        for band in range(num_bands):
            band_mask = (neg_normalized > band) & (neg_normalized <= (band + 1))
            if np.any(band_mask):
                # 计算当前波段的高度
                band_values = np.where(band_mask,
                                       np.minimum(neg_normalized - band, 1.0),
                                       0)

                # 为每个数据点创建矩形
                for j, value in enumerate(band_values):
                    if value > 0:
                        # 计算颜色（在负值颜色映射中的位置）
                        color_val = (band + value) / num_bands
                        color = neg_cmap(color_val)

                        # 绘制矩形
                        rect = Rectangle((j, y_base - (band + 1) * band_height),
                                         0.8, band_height,
                                         facecolor=color, edgecolor='none',
                                         linewidth=0.5)
                        ax.add_patch(rect)

    # 绘制正值部分（红色）
    pos_data = np.maximum(data, 0)
    if np.any(pos_data > 0):
        # 将正值归一化到[0, num_bands]
        pos_max = np.max(pos_data)
        if pos_max > 0:
            pos_normalized = (pos_data / pos_max) * num_bands
        else:
            pos_normalized = np.zeros_like(pos_data)

        # 绘制每个波段
        for band in range(num_bands):
            band_mask = (pos_normalized > band) & (pos_normalized <= (band + 1))
            if np.any(band_mask):
                # 计算当前波段的高度
                band_values = np.where(band_mask,
                                       np.minimum(pos_normalized - band, 1.0),
                                       0)

                # 为每个数据点创建矩形
                for j, value in enumerate(band_values):
                    if value > 0:
                        # 计算颜色（在正值颜色映射中的位置）
                        color_val = (band + value) / num_bands
                        color = pos_cmap(color_val)

                        # 绘制矩形
                        rect = Rectangle((j, y_base + band * band_height),
                                         0.8, band_height,
                                         facecolor=color, edgecolor='none',
                                         linewidth=0.5)
                        ax.add_patch(rect)

# 设置坐标轴
ax.set_xlim(-0.5, len(years) - 0.5)
ax.set_ylim(-num_bands * band_height - 0.5,
            len(districts) + (num_bands - 1) * band_height - 0.5)

# 设置x轴
x_ticks = np.arange(len(years))
# 每5年显示一个主要刻度
major_ticks = [i for i, year in enumerate(years) if year % 5 == 0]
ax.set_xticks(major_ticks)
ax.set_xticklabels([years[i] for i in major_ticks], fontsize=10)

# 每1年显示一个次要刻度
minor_ticks = x_ticks
ax.set_xticks(minor_ticks, minor=True)

# 设置y轴
y_ticks = np.arange(len(districts))
ax.set_yticks(y_ticks)
ax.set_yticklabels(districts[::-1], fontsize=11, fontweight='medium')  # 反转顺序

# 添加零线
for i in range(len(districts)):
    y_pos = len(districts) - i - 1
    ax.axhline(y=y_pos, color='black', linewidth=0.8, alpha=0.3, linestyle='-', zorder=1)

# 添加垂直网格线
for tick in major_ticks:
    ax.axvline(x=tick, color='gray', linewidth=0.5, alpha=0.3, linestyle='--', zorder=1)

# 添加标题和标签
ax.set_title('长沙市各行政区年升温速率地平线图 (1979-2024)',
             fontsize=18, fontweight='bold', pad=20)
ax.set_xlabel('年份', fontsize=14, fontweight='medium', labelpad=10)
ax.set_ylabel('行政区', fontsize=14, fontweight='medium', labelpad=10)

# 添加图例
from matplotlib.patches import Patch

# 创建颜色条
fig.subplots_adjust(right=0.85)
cbar_ax = fig.add_axes([0.88, 0.15, 0.02, 0.7])

# 创建归一化对象
norm = mpl.colors.TwoSlopeNorm(vmin=max_neg, vcenter=0, vmax=max_pos)

# 创建组合颜色映射
combined_colors = neg_colors + pos_colors
combined_cmap = LinearSegmentedColormap.from_list('combined', combined_colors, N=256)

# 创建颜色条
sm = plt.cm.ScalarMappable(cmap=combined_cmap, norm=norm)
sm.set_array([])
cbar = plt.colorbar(sm, cax=cbar_ax, orientation='vertical')
cbar.set_label('升温速率 (°C/年)', fontsize=12)
cbar.ax.tick_params(labelsize=10)

# 添加水平分割线的说明
text_x = -5  # 在y轴左侧
for i, (level, label) in enumerate([
    (num_bands * band_height, f"+{num_bands}σ"),
    (0, "平均值"),
    (-num_bands * band_height, f"-{num_bands}σ")
]):
    ax.text(text_x, level if i == 0 else (len(districts) - 1) / 2 + level,
            label, ha='right', va='center', fontsize=9, alpha=0.7)

# 调整布局
plt.tight_layout(rect=[0, 0, 0.85, 1])

# 设置背景色
ax.set_facecolor('#f8f9fa')

# 保存图像
plt.savefig('长沙年升温速率地平线图_改进版.png', dpi=300, bbox_inches='tight', facecolor='white')

# 显示图像
plt.show()

# 打印统计信息
print("=" * 60)
print("地平线图统计信息:")
print("=" * 60)
print(f"行政区数量: {len(districts)}")
print(f"时间跨度: {years[0]} - {years[-1]} ({len(years)}年)")
print(f"升温速率范围: {df['升温速率'].min():.4f} 到 {df['升温速率'].max():.4f} °C/年")
print(f"全局平均值: {global_mean:.4f} °C/年")
print(f"使用波段: 正负各{num_bands}个波段")
print("颜色说明:")
print("  蓝色系 (负值): 降温")
print("  红色系 (正值): 升温")
print("  颜色深度表示偏离平均值的程度")