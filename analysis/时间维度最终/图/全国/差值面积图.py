import pandas as pd
import plotly.graph_objects as go
import numpy as np
import glob
import os


# ==========================================
# 1. 数据加载 (逻辑不变)
# ==========================================
def load_changsha_data(folder_path):
    # (此处省略重复代码，与上一版相同，直接复制即可，或者保留你原来的load函数)
    # 为了代码简洁，假设你已经有了 df_c (长沙数据)
    # 真实运行时请保留完整的 load_changsha_data 函数
    print("正在加载长沙数据...")
    all_files = glob.glob(os.path.join(folder_path, "*.csv")) + glob.glob(os.path.join(folder_path, "*.xlsx"))
    yearly_data = []
    for filename in all_files:
        if '中国' in os.path.basename(filename) or '全国' in os.path.basename(filename): continue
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
    if not yearly_data: return pd.DataFrame()
    return pd.concat(yearly_data).groupby('Year')['城市平均气温(℃)'].mean().reset_index().sort_values('Year')


def load_national_data(file_path):
    print(f"正在加载全国数据...")
    try:
        df = pd.read_csv(file_path) if file_path.endswith('.csv') else pd.read_excel(file_path)
        if '年份' in df.columns and '平均温度' in df.columns:
            return df.groupby('年份')['平均温度'].mean().reset_index().rename(
                columns={'年份': 'Year', '平均温度': 'National_Temp'}).sort_values('Year')
        return pd.DataFrame()
    except:
        return pd.DataFrame()


# ==========================================
# 2. 核心：带播放功能的动态差值图
# ==========================================
# ==========================================
# 2. 核心：带播放功能的动态差值图 (修复版)
# ==========================================
def create_animated_difference_chart(df_merged):
    # 准备数据
    years = df_merged['Year'].tolist()
    y_c = df_merged['Changsha_Temp'].values
    y_n = df_merged['National_Temp'].values

    # --- A. 制作每一年的帧 (Frames) ---
    frames = []
    for i in range(len(years)):
        # 截取直到第 i 年的数据
        sub_years = years[:i + 1]
        sub_yc = y_c[:i + 1]
        sub_yn = y_n[:i + 1]

        # 重新计算当前帧的填充边界
        sub_above = np.where(sub_yc > sub_yn, sub_yc, sub_yn)
        sub_below = np.where(sub_yc < sub_yn, sub_yc, sub_yn)

        frames.append(go.Frame(
            data=[
                go.Scatter(x=sub_years, y=sub_yn),  # Trace 0
                go.Scatter(x=sub_years, y=sub_above),  # Trace 1
                go.Scatter(x=sub_years, y=sub_yn),  # Trace 2
                go.Scatter(x=sub_years, y=sub_below),  # Trace 3
                go.Scatter(x=sub_years, y=sub_yn),  # Trace 4
                go.Scatter(x=sub_years, y=sub_yc)  # Trace 5
            ],
            name=str(years[i])
        ))

    # --- B. 初始画面 (第一年) ---
    start_y = years[:1]
    start_yc = y_c[:1]
    start_yn = y_n[:1]

    fig = go.Figure(
        data=[
            # 0. 辅助基准
            go.Scatter(x=start_y, y=start_yn, mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'),
            # 1. 红色填充区
            go.Scatter(x=start_y, y=start_yc, mode='lines', line=dict(width=0),
                       fill='tonexty', fillcolor='rgba(231, 76, 60, 0.4)', name='长沙 > 全国', showlegend=True),
            # 2. 辅助基准
            go.Scatter(x=start_y, y=start_yn, mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'),
            # 3. 蓝色填充区
            go.Scatter(x=start_y, y=start_yn, mode='lines', line=dict(width=0),
                       fill='tonexty', fillcolor='rgba(149, 165, 166, 0.4)', name='长沙 < 全国', showlegend=True),
            # 4. 全国线
            go.Scatter(x=start_y, y=start_yn, mode='lines',
                       line=dict(color='#7f8c8d', width=2, dash='dash'), name='全国平均'),
            # 5. 长沙线
            go.Scatter(x=start_y, y=start_yc, mode='lines',
                       line=dict(color='#d35400', width=3), name='长沙市')
        ],
        frames=frames
    )

    # --- C. 布局设置 (修复重点) ---
    fig.update_layout(
        title=dict(text="<b>长沙 vs 全国：气温差异与变暖趋势对比</b>", y=0.96, x=0.5, xanchor='center'),
        plot_bgcolor='white',

        # 增加底部边距，防止按钮遮挡X轴
        margin=dict(b=100, t=80),

        xaxis=dict(
            title="年份",
            range=[min(years) - 1, max(years) + 2],
            type='linear',
            dtick=5,
            showgrid=True, gridcolor='#eee'
        ),

        yaxis=dict(
            title="气温 (°C)",
            range=[min(min(y_c), min(y_n)) - 1, max(max(y_c), max(y_n)) + 1],
            showgrid=True, gridcolor='#eee'
        ),

        # === 修复1 & 2：添加暂停键 + 调整位置 ===
        updatemenus=[dict(
            type="buttons",
            direction="left",  # 按钮横向排列
            x=0.5,  # 居中
            y=-0.25,  # 放在X轴下方更远的位置 (负数绝对值越大越靠下)
            xanchor="center",
            yanchor="top",
            pad={"r": 10, "t": 10},
            showactive=False,
            buttons=[
                # 播放按钮
                dict(
                    label="▶ 播放",
                    method="animate",
                    args=[None, dict(
                        frame=dict(duration=500, redraw=True),  # 修复3：速度由 100 改为 300 (数字越大越慢)
                        transition=dict(duration=150, easing="linear"),  # 添加过渡动画更丝滑
                        fromcurrent=True,
                        mode='immediate'
                    )]
                ),
                # 暂停按钮 (关键新增)
                dict(
                    label="⏸ 暂停",
                    method="animate",
                    args=[[None], dict(
                        frame=dict(duration=0, redraw=False),
                        mode='immediate',
                        transition=dict(duration=0)
                    )]
                )
            ]
        )],

        # 进度条
        sliders=[dict(
            steps=[dict(
                method='animate',
                args=[[str(y)], dict(
                    mode='immediate',
                    frame=dict(duration=300, redraw=True),  # 拖动进度条时的速度
                    transition=dict(duration=150)
                )],
                label=str(y)
            ) for y in years],
            currentvalue=dict(prefix="年份: ", font=dict(size=14)),
            pad=dict(t=50),  # 进度条离图表的距离
            x=0.05,  # 进度条长度调整
            len=0.9
        )]
    )

    output_file = "animated_comparison_chart_fixed.html"
    fig.write_html(output_file)
    print(f"✅ 修复版动态对比图已生成: {output_file}")



# ==========================================
# 运行
# ==========================================
if __name__ == "__main__":
    # 路径配置
    changsha_folder = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024"
    national_file = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\中国气温数据_完整版_1974_2024.xlsx"

    df_c = load_changsha_data(changsha_folder)
    df_n = load_national_data(national_file)

    # 只有当两个表列名都改好了(比如Changsha_Temp, National_Temp)，merge才不会报错
    if not df_c.empty and not df_n.empty:
        # 重命名列以确保 merge 成功
        df_c.columns = ['Year', 'Changsha_Temp']
        df_n.columns = ['Year', 'National_Temp']

        df_merge = pd.merge(df_c, df_n, on='Year', how='inner')
        create_animated_difference_chart(df_merge)
    else:
        print("数据读取失败")