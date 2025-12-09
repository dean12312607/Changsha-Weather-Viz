import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
import warnings

warnings.filterwarnings('ignore')
# 设置绘图风格
plt.style.use('seaborn-v0_8-darkgrid')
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

# 计算每年的排名（升温速率越高，排名越靠前）
rank_df = pivot_df.rank(axis=0, method='first', ascending=False)

# 创建自定义颜色方案
# 为每个行政区分配独特且美观的颜色
district_colors = {
    '芙蓉区': '#1f77b4',  # 蓝色
    '天心区': '#ff7f0e',  # 橙色
    '岳麓区': '#2ca02c',  # 绿色
    '开福区': '#d62728',  # 红色
    '雨花区': '#9467bd',  # 紫色
    '望城区': '#8c564b',  # 棕色
    '长沙县': '#e377c2',  # 粉色
    '宁乡市': '#7f7f7f',  # 灰色
    '浏阳市': '#bcbd22'  # 橄榄绿
}

# 如果没有预定义颜色的行政区，使用颜色映射
all_districts = rank_df.index.tolist()
for district in all_districts:
    if district not in district_colors:
        # 使用tab20颜色映射
        cmap = plt.cm.tab20
        idx = all_districts.index(district)
        district_colors[district] = cmap(idx % 20)

# 创建图形
fig, (ax, ax_legend) = plt.subplots(1, 2, figsize=(24, 14),
                                    gridspec_kw={'width_ratios': [6, 1]},
                                    dpi=150)

# 绘制凹凸图
# 为每个行政区绘制排名线
for district in rank_df.index:
    ranks = rank_df.loc[district].values

    # 绘制主线条
    linewidth = 3.0 if district in ['芙蓉区', '天心区', '岳麓区'] else 2.0
    alpha = 0.9 if district in ['芙蓉区', '天心区', '岳麓区'] else 0.7

    ax.plot(years, ranks,
            label=district,
            color=district_colors[district],
            linewidth=linewidth,
            alpha=alpha,
            marker='o',
            markersize=5 if district in ['芙蓉区', '天心区', '岳麓区'] else 3,
            markeredgecolor='white',
            markeredgewidth=0.5)

    # 添加线条下的填充
    ax.fill_between(years, ranks, len(districts) + 1,
                    color=district_colors[district],
                    alpha=0.08)

    # 在关键年份添加标注（开始、结束、极值点）
    if district in ['芙蓉区', '天心区', '岳麓区', '开福区', '雨花区']:
        # 起始点
        ax.annotate(district,
                    xy=(years[0], ranks[0]),
                    xytext=(years[0] - 1.5, ranks[0]),
                    fontsize=10,
                    fontweight='bold' if district in ['芙蓉区', '天心区'] else 'normal',
                    color=district_colors[district],
                    ha='right',
                    va='center',
                    bbox=dict(boxstyle="round,pad=0.3",
                              facecolor='white',
                              edgecolor=district_colors[district],
                              alpha=0.8))

        # 结束点
        ax.annotate(district,
                    xy=(years[-1], ranks[-1]),
                    xytext=(years[-1] + 1.5, ranks[-1]),
                    fontsize=10,
                    fontweight='bold' if district in ['芙蓉区', '天心区'] else 'normal',
                    color=district_colors[district],
                    ha='left',
                    va='center',
                    bbox=dict(boxstyle="round,pad=0.3",
                              facecolor='white',
                              edgecolor=district_colors[district],
                              alpha=0.8))

    # 标记每个行政区的最高和最低排名（极值点）
    min_rank_idx = np.argmin(ranks)  # 最好排名（数值最小）
    max_rank_idx = np.argmax(ranks)  # 最差排名（数值最大）

    # 标记最低排名（最好表现）
    if district in ['芙蓉区', '天心区', '岳麓区']:
        ax.annotate(f'最佳\n第{int(ranks[min_rank_idx])}名',
                    xy=(years[min_rank_idx], ranks[min_rank_idx]),
                    xytext=(years[min_rank_idx], ranks[min_rank_idx] - 0.7),
                    fontsize=9,
                    color=district_colors[district],
                    ha='center',
                    va='top',
                    arrowprops=dict(arrowstyle="->",
                                    color=district_colors[district],
                                    alpha=0.6,
                                    linewidth=1.5))

    # 标记最高排名（最差表现）
    if district in ['开福区', '雨花区']:
        ax.annotate(f'最差\n第{int(ranks[max_rank_idx])}名',
                    xy=(years[max_rank_idx], ranks[max_rank_idx]),
                    xytext=(years[max_rank_idx], ranks[max_rank_idx] + 0.7),
                    fontsize=9,
                    color=district_colors[district],
                    ha='center',
                    va='bottom',
                    arrowprops=dict(arrowstyle="->",
                                    color=district_colors[district],
                                    alpha=0.6,
                                    linewidth=1.5))

# 设置坐标轴
ax.set_xlim(years[0] - 1, years[-1] + 1)
ax.set_ylim(0.5, len(districts) + 0.5)

# 反转y轴，使排名第1在最上面
ax.invert_yaxis()

# 设置x轴刻度
# 每5年显示一个主要刻度
x_ticks = [year for year in years if year % 5 == 0]
ax.set_xticks(x_ticks)
ax.set_xticklabels(x_ticks, fontsize=11, fontweight='medium')

# 添加次要刻度
ax.set_xticks(years, minor=True)

# 设置y轴刻度
y_ticks = np.arange(1, len(districts) + 1)
ax.set_yticks(y_ticks)
ax.set_yticklabels(y_ticks, fontsize=11, fontweight='medium')

# 添加坐标轴标签
ax.set_xlabel('年份', fontsize=14, fontweight='bold', labelpad=10)
ax.set_ylabel('排名 (1 = 升温最快)', fontsize=14, fontweight='bold', labelpad=10)

# 添加标题
ax.set_title('长沙市各行政区年升温速率排名对比 (1979-2024)',
             fontsize=20, fontweight='bold', pad=20)

# 添加排名说明
ax.text(0.02, 0.02, '注：排名第1表示当年升温速率最高（升温最快）',
        transform=ax.transAxes, fontsize=11,
        bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9))

# 添加关键事件标记
# 标记特殊年份（如果数据中有显著变化）
significant_years = [1998, 2007, 2011, 2018, 2024]
for year in significant_years:
    if year in years:
        idx = list(years).index(year)
        # 添加垂直线
        ax.axvline(x=year, color='gray', linestyle='--', alpha=0.4, linewidth=1)
        # 添加年份标签
        ax.text(year, len(districts) + 0.2, str(year),
                ha='center', va='bottom', fontsize=10,
                fontweight='bold', color='gray', alpha=0.8)

# 添加排名分区背景色
for i in range(1, len(districts) + 1):
    if i <= 3:  # 前三名
        ax.axhspan(i - 0.5, i + 0.5, facecolor='#d4edda', alpha=0.2)
    elif i >= len(districts) - 2:  # 后三名
        ax.axhspan(i - 0.5, i + 0.5, facecolor='#f8d7da', alpha=0.2)
    elif i == len(districts) // 2:  # 中间名次
        ax.axhspan(i - 0.5, i + 0.5, facecolor='#fff3cd', alpha=0.2)

# 在右侧图例区域创建详细图例
ax_legend.axis('off')  # 关闭坐标轴

# 创建表格显示行政区最终排名
final_ranks = rank_df[years[-1]].sort_values()
legend_text = "2024年最终排名:\n\n"
for rank, (district, value) in enumerate(final_ranks.items(), 1):
    legend_text += f"{rank}. {district}\n"

ax_legend.text(0.1, 0.95, legend_text,
               transform=ax_legend.transAxes,
               fontsize=12, fontweight='bold',
               verticalalignment='top',
               bbox=dict(boxstyle="round,pad=0.5",
                         facecolor='white',
                         edgecolor='gray',
                         alpha=0.9))

# 添加排名变化趋势统计
rank_changes = []
for district in districts:
    start_rank = rank_df.loc[district, years[0]]
    end_rank = rank_df.loc[district, years[-1]]
    change = end_rank - start_rank

    if change < 0:
        trend = "↑ 上升"
    elif change > 0:
        trend = "↓ 下降"
    else:
        trend = "→ 持平"

    rank_changes.append(f"{district}: {trend} ({abs(change):.0f}位)")

# 选择几个代表性行政区显示趋势
selected_changes = ["芙蓉区", "天心区", "岳麓区", "宁乡市", "浏阳市"]
change_text = "\n排名趋势变化:\n"
for district in selected_changes:
    if district in rank_df.index:
        start_rank = rank_df.loc[district, years[0]]
        end_rank = rank_df.loc[district, years[-1]]
        change = end_rank - start_rank

        if change < 0:
            trend = "↑"
            color = "green"
        elif change > 0:
            trend = "↓"
            color = "red"
        else:
            trend = "→"
            color = "gray"

        change_text += f"{district}: {trend} {abs(change):.0f}位\n"

ax_legend.text(0.1, 0.5, change_text,
               transform=ax_legend.transAxes,
               fontsize=11,
               verticalalignment='top',
               bbox=dict(boxstyle="round,pad=0.5",
                         facecolor='white',
                         edgecolor='gray',
                         alpha=0.9))

# 添加整体排名稳定性统计
stability_scores = []
for district in districts:
    ranks = rank_df.loc[district].values
    # 计算排名标准差（越小越稳定）
    stability = np.std(ranks)
    stability_scores.append((district, stability))

# 按稳定性排序
stability_scores.sort(key=lambda x: x[1])
most_stable = stability_scores[0][0]
least_stable = stability_scores[-1][0]

stability_text = f"\n排名稳定性:\n最稳定: {most_stable}\n最波动: {least_stable}"
ax_legend.text(0.1, 0.2, stability_text,
               transform=ax_legend.transAxes,
               fontsize=11,
               verticalalignment='top',
               bbox=dict(boxstyle="round,pad=0.5",
                         facecolor='white',
                         edgecolor='gray',
                         alpha=0.9))

# 调整布局
plt.tight_layout()

# 保存图像
output_path = r"D:\PythonDrawing\数据计算\长沙年升温速率排名凹凸图.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')

print(f"图像已保存到: {output_path}")

# 显示图像
plt.show()

# 打印统计信息
print("=" * 60)
print("凹凸图统计信息:")
print("=" * 60)
print(f"行政区数量: {len(districts)}")
print(f"时间跨度: {years[0]} - {years[-1]} ({len(years)}年)")

# 计算排名变化统计
print("\n排名变化分析:")
for district in ['芙蓉区', '天心区', '岳麓区', '开福区', '雨花区']:
    if district in rank_df.index:
        start_rank = rank_df.loc[district, years[0]]
        end_rank = rank_df.loc[district, years[-1]]
        change = end_rank - start_rank
        direction = "上升" if change < 0 else "下降" if change > 0 else "持平"
        print(
            f"{district}: {years[0]}年排名第{int(start_rank)} → {years[-1]}年排名第{int(end_rank)} ({direction}{abs(change):.0f}位)")

print("\n2024年最终排名:")
for i, (district, rank) in enumerate(final_ranks.items(), 1):
    print(f"{i}. {district} (排名第{int(rank)})")