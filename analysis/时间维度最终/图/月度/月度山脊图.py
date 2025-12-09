import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import glob
import os


# ==========================================
# 0. 基础设置
# ==========================================
def setup_chinese_font():
    """设置中文字体支持 (Windows环境优化)"""
    # 优先使用黑体和微软雅黑，最后回退到 Arial
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial']
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示为方框的问题
    print("✅ 中文字体设置完成")


setup_chinese_font()


# ==========================================
# 1. 通用数据读取函数
# ==========================================
def load_all_files(folder_path):
    if not os.path.exists(folder_path):
        print("❌ 错误：路径不存在！")
        return pd.DataFrame()

    print(f"📂 正在扫描文件夹: {folder_path}")
    # 同时匹配 xlsx 和 csv
    all_files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.csv"))

    df_list = []
    for f in all_files:
        try:
            df = pd.read_excel(f) if f.endswith('.xlsx') else pd.read_csv(f)
            # 确保关键列存在
            if '日期' in df.columns and '城市平均气温(℃)' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'])
                temp = df[['日期', '城市平均气温(℃)']].copy()
                temp['Year'] = temp['日期'].dt.year
                temp['Month'] = temp['日期'].dt.month
                df_list.append(temp)
        except Exception as e:
            print(f"⚠️ 读取文件出错 {os.path.basename(f)}: {e}")

    if not df_list:
        print("❌ 未找到有效数据")
        return pd.DataFrame()

    full_df = pd.concat(df_list, ignore_index=True).sort_values('日期')
    print(f"✅ 数据加载完毕！跨度: {full_df['Year'].min()}-{full_df['Year'].max()} ({len(full_df)} 条记录)")
    return full_df


# ==========================================
# 2. 绘制山脊图 (Ridgeline Plot)
# ==========================================
def plot_ridgeline(df):
    if df.empty: return
    print("🎨 正在绘制山脊图...")

    # 数据准备：生成年代标签 (如 1980s)
    df = df.copy()
    df['Decade'] = (df['Year'] // 10 * 10).astype(str) + 's'
    decades = sorted(df['Decade'].unique(), reverse=True)  # 倒序排列

    # 设置风格
    sns.set_theme(style="white", rc={"axes.facecolor": (0, 0, 0, 0), 'font.sans-serif': ['SimHei', 'Microsoft YaHei']})
    pal = sns.cubehelix_palette(len(decades), rot=-.25, light=.7)

    # 创建 FacetGrid
    g = sns.FacetGrid(df, row="Decade", hue="Decade", aspect=15, height=1.2, palette=pal, row_order=decades)

    # 绘制密度曲线
    g.map(sns.kdeplot, "城市平均气温(℃)", clip_on=False, fill=True, alpha=0.7, linewidth=1.5)
    g.map(sns.kdeplot, "城市平均气温(℃)", clip_on=False, color="w", lw=2)  # 白色轮廓
    g.refline(y=0, linewidth=2, linestyle="-", color=None, clip_on=False)  # 基准线

    # 标签美化函数
    def label(x, color, label):
        ax = plt.gca()
        ax.text(0, .2, label, fontweight="bold", color=color, ha="left", va="center", transform=ax.transAxes)

    g.map(label, "城市平均气温(℃)")

    # 调整布局
    g.figure.subplots_adjust(hspace=-.35)
    g.set_titles("")
    g.set(yticks=[], ylabel="")
    g.despine(bottom=True, left=True)

    plt.suptitle('长沙气温年代际分布演变 (1974-2024)', fontsize=16, y=0.95)

    output_file = 'changsha_ridgeline.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ 图片已保存: {output_file}")


# ==========================================
# 3. 绘制月度像素热力图 (Interactive Heatmap)
# ==========================================
def plot_pixel_heatmap(df):
    if df.empty: return
    print("📊 正在绘制交互式热力图...")

    # 数据透视 (Year x Month)
    df_monthly = df.groupby(['Year', 'Month'])['城市平均气温(℃)'].mean().reset_index()
    heatmap_data = df_monthly.pivot(index='Year', columns='Month', values='城市平均气温(℃)')

    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns,
        y=heatmap_data.index,
        colorscale='RdBu_r',  # 红蓝反转，红色代表高温
        colorbar=dict(title='月均温 (°C)'),
        xgap=1, ygap=1,  # 像素间距
        hovertemplate='<b>%{y}年%{x}月</b><br>平均气温: %{z:.1f}°C<extra></extra>'
    ))

    fig.update_layout(
        title='<b>长沙月度气温长期演变热力图 (1974-2024)</b>',
        font=dict(family="Microsoft YaHei, SimHei"),  # 确保Plotly也使用中文字体
        xaxis=dict(
            title='月份',
            tickmode='array',
            tickvals=list(range(1, 13)),
            ticktext=[f'{i}月' for i in range(1, 13)],
            side='bottom'
        ),
        yaxis=dict(title='年份', autorange='reversed'),  # 年份从上到下
        plot_bgcolor='white'
    )

    output_file = 'changsha_heatmap.html'
    fig.write_html(output_file)
    print(f"✅ 网页已保存: {output_file}")


# ==========================================
# 主程序
# ==========================================
if __name__ == "__main__":
    # 路径保持不变
    folder_path = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024"

    df = load_all_files(folder_path)
    if not df.empty:
        plot_ridgeline(df)
        plot_pixel_heatmap(df)