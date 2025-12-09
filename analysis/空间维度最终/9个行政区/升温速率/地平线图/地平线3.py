import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import os
import seaborn as sns

# 设置中文字体和图形样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False  # 正常显示负号
plt.rcParams['figure.dpi'] = 150
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False

# 自定义颜色映射：从深蓝 -> 浅蓝 -> 白 -> 浅红 -> 深红
colors = ['#2166ac', '#67a9cf', '#d1e5f0', '#fddbc7', '#ef8a62', '#b2182b']
cmap_name = 'custom_diverging'
custom_cmap = LinearSegmentedColormap.from_list(cmap_name, colors, N=256)

# 读取数据
file_path = r"D:\PythonDrawing\数据计算\年升温速率.csv"
df = pd.read_csv(file_path)

# 数据校验
assert '行政区' in df.columns and '年份' in df.columns and '升温速率' in df.columns, \
    "CSV文件必须包含列：'行政区', '年份', '升温速率'"

# 确保年份是整数类型
df['年份'] = pd.to_numeric(df['年份'], errors='coerce')
df = df.dropna(subset=['年份']).astype({'年份': int})

# 过滤年份范围
df = df[(df['年份'] >= 1979) & (df['年份'] <= 2024)]

# 获取唯一行政区并排序（按名称）
districts = sorted(df['行政区'].unique())
n_districts = len(districts)

# 创建透视表：行=行政区，列=年份，值=升温速率
pivot_df = df.pivot(index='行政区', columns='年份', values='升温速率')

# 确保所有年份都在列中（补全缺失年份）
years = np.arange(1979, 2025)
pivot_df = pivot_df.reindex(columns=years).reindex(districts)

# 开始绘图
fig, ax = plt.subplots(figsize=(16, 9))

# 绘制热力图（地平线图本质是带颜色映射的矩阵图）
im = ax.imshow(pivot_df, aspect='auto', cmap=custom_cmap, vmin=-0.15, vmax=0.15, interpolation='none')

# 设置坐标轴标签
ax.set_xticks(np.arange(0, len(years), 5))  # 每5年一个刻度
ax.set_xticklabels(years[::5], rotation=0)
ax.set_yticks(np.arange(n_districts))
ax.set_yticklabels(pivot_df.index, fontsize=12)

# 添加网格线（在年份之间）
for x in range(0, len(years) + 1):
    if x % 5 == 0:  # 只画每5年的竖线
        ax.axvline(x - 0.5, color='gray', linestyle='-', linewidth=0.5, alpha=0.3)

# 添加横向分隔线，区分不同行政区
for y in range(n_districts):
    ax.axhline(y - 0.5, color='black', linestyle='-', linewidth=0.8, alpha=0.2)

# 标题与标签
ax.set_title('长沙市各行政区年升温速率（1974–2024）\nHorizon Heatmap of Annual Warming Rate',
             fontsize=18, fontweight='bold', pad=20)
ax.set_xlabel('年份', fontsize=12, fontweight='semibold')
ax.set_ylabel('行政区', fontsize=12, fontweight='semibold')

# 添加颜色条
cbar = plt.colorbar(im, ax=ax, shrink=0.8, aspect=20, pad=0.02)
cbar.set_label('升温速率 (°C/年)', fontsize=11)
cbar.ax.tick_params(labelsize=10)

# 美化布局
plt.tight_layout(rect=[0, 0, 1, 0.95])  # 为标题留出空间

# 输出路径
output_path = r"D:\PythonDrawing\结果输出\长沙升温速率地平线图111.png"

# ✅ 确保输出文件夹存在
output_dir = os.path.dirname(output_path)
os.makedirs(output_dir, exist_ok=True)

# 保存高清图
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"图表已保存至：{output_path}")

# 显示图像
plt.show()