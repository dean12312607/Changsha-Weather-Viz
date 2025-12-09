import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
import glob
import os

plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False    # 用来正常显示负号 (距平图会有负数，这个很重要)
# ==========================================
# 1. 数据读取与处理 (通用逻辑)
# ==========================================
def load_data(folder_path):
    print("正在读取数据...")
    # 搜索 csv 和 xlsx
    all_files = glob.glob(os.path.join(folder_path, "*.csv")) + glob.glob(os.path.join(folder_path, "*.xlsx"))

    yearly_data = []
    for filename in all_files:
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(filename)
            else:
                df = pd.read_excel(filename)

            if '日期' in df.columns and '城市平均气温(℃)' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'])
                df['Year'] = df['日期'].dt.year
                grp = df.groupby('Year')['城市平均气温(℃)'].mean().reset_index()
                yearly_data.append(grp)
        except:
            pass

    if not yearly_data:
        return pd.DataFrame()

    df_final = pd.concat(yearly_data).groupby('Year')['城市平均气温(℃)'].mean().reset_index()
    df_final.columns = ['Year', 'AvgTemp']
    return df_final.sort_values('Year').reset_index(drop=True)


# ==========================================
# 2. 绘制 Ed Hawkins 风格距平图
# ==========================================
def plot_anomaly_chart(df):
    if df.empty:
        print("没有数据，无法绘图。")
        return

    # --- A. 核心计算：距平值 (Anomaly) ---
    # 计算50年的长期平均值 (Climatological Baseline)
    baseline_temp = df['AvgTemp'].mean()

    # 计算每一年的距平 (当年气温 - 长期平均)
    df['Anomaly'] = df['AvgTemp'] - baseline_temp

    # --- B. 颜色映射 (Color Mapping) ---
    # 我们不只用红和蓝，我们要用深浅不同的红蓝来表示严重程度
    # 使用 'RdBu_r' 极地色系 (Red-Blue reversed)，蓝色代表冷，红色代表热
    norm = mcolors.TwoSlopeNorm(vmin=df['Anomaly'].min(), vcenter=0, vmax=df['Anomaly'].max())
    cmap = plt.cm.get_cmap('RdBu_r')

    # 为每一根柱子生成颜色
    colors = [cmap(norm(val)) for val in df['Anomaly']]

    # --- C. 绘图 ---
    # 设置画布，宽一点，适合网页横幅
    fig, ax = plt.subplots(figsize=(14, 7), dpi=300)

    # 画柱状图
    bars = ax.bar(df['Year'], df['Anomaly'], color=colors, width=0.8, zorder=3)
    ax.set_ylim(bottom=-1.8, top=1.8)
    # 画基准线 (0轴)
    ax.axhline(0, color='black', linewidth=1, linestyle='-', alpha=0.8, zorder=4)

    # --- D. 高级视觉装饰 ---

    # 1. 动态标注基准线数值
    ax.text(df['Year'].min(), 0.05, f'50年平均气温基准线: {baseline_temp:.1f}°C',
            fontsize=10, style='italic', color='#555', va='bottom')

    # 2. 标题
    plt.title('长沙市气温距平分析 (1974-2024)', fontsize=20, fontweight='bold', pad=20, color='#333')


    # 3. 坐标轴美化
    ax.set_ylabel('气温差异 (°C)', fontsize=12, color='#555')
    # X轴刻度：每5年显示一次
    ax.set_xticks(np.arange(df['Year'].min(), df['Year'].max() + 1, 5))

    # 去除多余边框 (Spines)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_color('#ccc')
    ax.spines['left'].set_color('#ccc')

    # 添加淡网格
    ax.grid(axis='y', linestyle='--', alpha=0.3, zorder=0)

    # 4. 标注极值 (最热和最冷的一年)
    # 最热
    max_idx = df['Anomaly'].idxmax()
    ax.text(df.iloc[max_idx]['Year'], df.iloc[max_idx]['Anomaly'] + 0.1,
            f"+{df.iloc[max_idx]['Anomaly']:.1f}°C",
            ha='center', fontsize=9, fontweight='bold', color='#a50f15')

    # 最冷
    min_idx = df['Anomaly'].idxmin()
    ax.text(df.iloc[min_idx]['Year'], df.iloc[min_idx]['Anomaly'] - 0.2,
            f"{df.iloc[min_idx]['Anomaly']:.1f}°C",
            ha='center', fontsize=9, fontweight='bold', color='#08519c')

    plt.tight_layout(rect=[0, 0, 1, 0.90])

    # 保存图片
    output_file = 'temperature_anomaly_bar.png'
    plt.savefig(output_file, transparent=False)  # 设为True背景透明，False背景白
    print(f"图表已生成: {output_file}")
    # plt.show()


# ==========================================
# 运行
# ==========================================
if __name__ == "__main__":
    folder_path = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024"  # <--- 请在这里填入你的路径
    df = load_data(folder_path)
    plot_anomaly_chart(df)