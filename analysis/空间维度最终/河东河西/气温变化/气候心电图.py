import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patheffects as path_effects
import os

# === 1. 设置路径与输出目录 ===
data_temp_path = r"D:\PythonDrawing\数据计算\河东河西气温.csv"
output_dir = r"D:\PythonDrawing\output"
os.makedirs(output_dir, exist_ok=True)

# === 2. 读取并处理数据，并检查内容 ===
print("🔍 正在读取数据...")
df = pd.read_csv(data_temp_path)

# 检查列名是否正确
print(f"📋 列名: {list(df.columns)}")
df['年份'] = df['年份'].astype(int)

# 打印地区有哪些值（关键！防止因名字不一致导致筛选失败）
print(f"📍 地区字段唯一值: {df['地区'].unique()}")

# 根据实际情况调整地区名称（常见情况如下）：
# 假设实际是 '河东' 和 '河西'，而不是 '河东地区'
# 我们尝试两种常见命名方式，优先使用精确匹配
valid_regions = df['地区'].unique()

if '河东地区' in valid_regions:
    hedong_name, hexi_name = '河东地区', '河西地区'
elif '河东' in valid_regions:
    hedong_name, hexi_name = '河东', '河西'
else:
    # 如果都不匹配，取前两个不同值
    unique_areas = df['地区'].unique()
    hedong_name, hexi_name = unique_areas[0], unique_areas[1]
    print(f"⚠️ 未识别地区名，默认使用: {hedong_name}, {hexi_name}")

# 提取河东和河西数据
hedong = df[df['地区'] == hedong_name].copy().set_index('年份').sort_index()
hexi = df[df['地区'] == hexi_name].copy().set_index('年份').sort_index()

# === 3. 检查数据是否为空（关键调试步骤）===
if hedong.empty:
    raise ValueError(f"❌ 错误：未找到 '{hedong_name}' 的数据，请检查地区字段名是否正确！")
if hexi.empty:
    raise ValueError(f"❌ 错误：未找到 '{hexi_name}' 的数据，请检查地区字段名是否正确！")

print(f"✅ 成功加载数据：河东 {len(hedong)} 年，河西 {len(hexi)} 年")

# === 4. 定义变量 ===
years = sorted(df['年份'].unique())
variables = ['年平均最低气温', '年均温', '年平均最高气温']
labels = ['年最低温', '年均温', '年最高温']

# 颜色风格参考 OWID
colors = ['#9ecae1', '#4292c6', '#cb181d']

# 垂直偏移量（使三条曲线平行不重叠）
offsets = {
    '年平均最低气温': 0.0,
    '年均温': 3.0,
    '年平均最高气温': 6.0
}
vertical_labels = ['年最低温', '年均温', '年最高温']

# 极端高温年（根据需要调整）
extreme_years = [2003, 2013, 2017, 2022]

# === 5. 设置绘图风格（统一配置）===
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["SimHei", "Arial Unicode MS", "DejaVu Sans"],  # 支持中文
    "axes.unicode_minus": False,  # 显示负号
    "figure.figsize": (14, 8),
    "figure.dpi": 150,
    "axes.labelsize": 11,
    "axes.titlesize": 16,
    "axes.titleweight": "bold",
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
})

fig, ax = plt.subplots(figsize=(14, 8), dpi=150)
fig.patch.set_facecolor('white')
ax.set_facecolor('#f8f8f8')

# === 6. 绘制背景分段：前25年 vs 后25年 ===
ax.axvspan(1974, 1998.5, color='#e6f2ff', alpha=0.4, label='前25年 (1974–1998)')
ax.axvspan(1998.5, 2024, color='#fff2e6', alpha=0.4, label='后25年 (1999–2024)')
ax.axvline(1998.5, color='#999999', linestyle='--', linewidth=1.2, alpha=0.7)

# === 7. 绘制河东与河西的“心电波” ===
for i, var in enumerate(variables):
    offset = offsets[var]

    # 检查变量是否存在
    if var not in hedong.columns or var not in hexi.columns:
        print(f"⚠️ 跳过变量 '{var}'：不存在于数据中")
        continue

    # 获取有效年份交集（避免对齐错误）
    common_years = sorted(set(hedong.index) & set(hexi.index))
    if len(common_years) == 0:
        continue

    # 河东：橙色实线
    y_hedong = hedong.loc[common_years, var] + offset
    ax.plot(common_years, y_hedong, color='#fd8d3c', linewidth=2.5,
            alpha=0.9, solid_capstyle='round', label='_nolegend_')

    # 河西：蓝色实线
    y_hexi = hexi.loc[common_years, var] + offset
    ax.plot(common_years, y_hexi, color='#3182bd', linewidth=2.5,
            alpha=0.9, solid_capstyle='round', label='_nolegend_')

    # 左侧添加垂直标签（清晰标识每条波形）
    ax.text(1973.5, offset, vertical_labels[i],
            va='center', ha='right', fontsize=12, color='#333333', weight='normal')

# === 8. 标记极端高温年（“警报红闪”效果）===
for yr in extreme_years:
    if yr not in years:
        continue

    for var in variables:
        if var not in hedong.columns:
            continue
        offset = offsets[var]

        # 尝试从河东或河西获取Y位置（任一即可）
        y_pos = None
        if yr in hedong.index:
            y_pos = hedong.loc[yr, '年平均最高气温'] + offsets['年平均最高气温']
        elif yr in hexi.index:
            y_pos = hexi.loc[yr, '年平均最高气温'] + offsets['年平均最高气温']

        if y_pos is None:
            continue

        # 绘制红色脉冲竖线（模拟ECG报警）
        ax.vlines(x=yr, ymin=y_pos - 0.8, ymax=y_pos + 0.8,
                  colors='red', linewidth=3.5, alpha=0.9, zorder=5)

        # 添加五角星标记
        ax.scatter(yr, y_pos + 1.0, s=50, color='red', marker='*', zorder=6,
                  edgecolors='white', linewidth=1.0)

        # 标注年份（带描边增强可读性）
        txt = ax.text(yr, y_pos + 1.8, str(yr), fontsize=10, color='red',
                      ha='center', weight='bold')
        txt.set_path_effects([path_effects.withStroke(linewidth=2, foreground='white', alpha=0.9)])

# === 9. 美化图表 ===
ax.set_xlim(1973.8, 2024.2)
ax.set_ylim(-1.0, 9.0)  # 根据偏移量调整，确保所有内容可见

# 隐藏y轴刻度
ax.set_yticks([])
ax.spines['left'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_color('#aaaaaa')
ax.tick_params(axis='x', colors='#555555', length=4)

ax.set_xlabel('年份', fontsize=12, color='#333333', labelpad=10)

# 标题
ax.set_title('长沙河东与河西地区气候“心电图”对比\n1974–2024年气温演化趋势（含最低、均、最高温）',
             fontsize=16, color='#111111', weight='bold', pad=20)

# 自定义图例
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], color='#fd8d3c', lw=2.5, label='河东地区'),
    Line2D([0], [0], color='#3182bd', lw=2.5, label='河西地区'),
    Line2D([0], [0], color='red', lw=2.5, label='异常高温年警报')
]
ax.legend(handles=legend_elements, loc='upper left',
          frameon=True, fancybox=True, facecolor='white', framealpha=0.9, edgecolor='none')

# 底部说明文字
fig.text(0.12, 0.02,
         '注：三条波形分别为年最低温、年均温、年最高温，已垂直偏移以便观察；基线抬升反映长期变暖趋势',
         fontsize=9, color='#666666', alpha=0.8)

# === 10. 保存与显示 ===
plt.tight_layout(rect=[0, 0.04, 1, 0.96])  # 为底部文字留空间
save_path = os.path.join(output_dir, '长沙气候心电图_ECG_对比图.png')
plt.savefig(save_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
plt.show()

print(f"✅ 气候心电图已成功保存至：{save_path}")
