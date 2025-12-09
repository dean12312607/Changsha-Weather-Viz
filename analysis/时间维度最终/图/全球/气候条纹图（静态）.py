import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import glob
import os
import numpy as np

# ==========================================
# 0. 全局设置
# ==========================================
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False


# ==========================================
# 1. 数据读取 (适配您的文件格式)
# ==========================================
def load_climate_data(folder_path):
    print(f"📂 正在扫描文件夹: {folder_path}")
    if not os.path.exists(folder_path):
        print("❌ 路径不存在")
        return pd.DataFrame()

    # 扫描所有的 xlsx 和 csv 文件
    all_files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.csv"))

    df_list = []
    print(f"🔍 发现 {len(all_files)} 个文件，开始读取...")

    for f in all_files:
        try:
            # 逻辑：
            # 1. 如果是 Excel，通常数据在"城市日气温" sheet里，或者直接读第一个sheet
            # 2. 如果是 CSV，直接读取
            # 3. 必须包含 '日期' 和 '城市平均气温(℃)'

            if f.endswith('.xlsx'):
                # 尝试读取特定的 Sheet，如果报错则读取默认 Sheet
                try:
                    df = pd.read_excel(f, sheet_name='城市日气温')
                except:
                    df = pd.read_excel(f)
            else:
                df = pd.read_csv(f)

            # 关键列检查
            if '日期' in df.columns and '城市平均气温(℃)' in df.columns:
                temp_df = df[['日期', '城市平均气温(℃)']].copy()
                temp_df['日期'] = pd.to_datetime(temp_df['日期'])
                temp_df['Year'] = temp_df['日期'].dt.year

                # 计算该文件的年均温（防止日数据量过大，先做一次聚合）
                yearly_grp = temp_df.groupby('Year')['城市平均气温(℃)'].mean().reset_index()
                df_list.append(yearly_grp)
        except Exception as e:
            # print(f"跳过文件 {os.path.basename(f)}: {e}")
            pass

    if not df_list:
        print("❌ 未提取到有效温度数据")
        return pd.DataFrame()

    # 合并所有年份数据
    full_df = pd.concat(df_list, ignore_index=True)
    # 再次按年聚合（处理可能存在的重复年份数据）
    final_df = full_df.groupby('Year')['城市平均气温(℃)'].mean().reset_index()
    final_df.columns = ['Year', 'AvgTemp']

    # 筛选 1974-2024
    final_df = final_df[(final_df['Year'] >= 1974) & (final_df['Year'] <= 2024)]

    return final_df.sort_values('Year').reset_index(drop=True)


# ==========================================
# 2. 绘制气候条纹图 (Warming Stripes)
# ==========================================
def plot_warming_stripes(df):
    if df.empty: return

    print("🎨 正在生成气候条纹图...")

    # --- A. 计算距平 (Anomaly) ---
    # 基准线：这里使用 1974-2024 全时段平均值
    baseline = df['AvgTemp'].mean()
    df['Anomaly'] = df['AvgTemp'] - baseline

    # --- B. 颜色映射 ---
    # 使用 RdBu_r (红蓝反转)，蓝色=冷(负距平)，红色=热(正距平)
    # vcenter=0 确保 0 距平是白色的
    norm = mcolors.TwoSlopeNorm(vmin=df['Anomaly'].min(), vcenter=0, vmax=df['Anomaly'].max())
    cmap = plt.get_cmap('RdBu_r')

    # --- C. 绘图 ---
    fig, ax = plt.subplots(figsize=(12, 2), dpi=300)  # 长条形画布

    # 绘制条纹：使用 bar 图，宽度设为 1.0 (无缝连接)
    # y=1 表示条纹高度填满
    ax.bar(df['Year'], height=1, width=1.0,
           color=[cmap(norm(val)) for val in df['Anomaly']],
           align='edge')  # 对齐方式

    # --- D. 极简风格化 (去除坐标轴) ---
    ax.set_axis_off()

    # 锁定 X 轴范围
    ax.set_xlim(df['Year'].min(), df['Year'].max() + 1)
    ax.set_ylim(0, 1)

    # --- E. 添加极简标注 ---
    # 左下角：开始年份
    ax.text(df['Year'].min(), 0.05, str(int(df['Year'].min())),
            fontsize=12, color='white', fontweight='bold', ha='left')

    # 右下角：结束年份
    ax.text(df['Year'].max() + 1, 0.05, str(int(df['Year'].max())),
            fontsize=12, color='white', fontweight='bold', ha='right')

    # 中间标题 (可选，通常条纹图不加标题，或者加在很小的地方)
    ax.text(df['Year'].mean(), 0.5, 'CHANGSHA (1974-2024)',
            fontsize=20, color='white', alpha=0.3,
            ha='center', va='center', fontweight='bold')

    plt.tight_layout()

    output_file = 'changsha_warming_stripes.png'
    plt.savefig(output_file, bbox_inches='tight', pad_inches=0)
    print(f"✅ 气候条纹图已生成: {output_file}")
    plt.show()


# ==========================================
# 运行入口
# ==========================================
if __name__ == "__main__":
    # 请修改为存放所有年份 Excel/CSV 的文件夹路径
    folder_path = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024"

    df = load_climate_data(folder_path)
    if not df.empty:
        print(f"数据概览:\n{df.head()}")
        plot_warming_stripes(df)