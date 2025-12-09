import pandas as pd
import plotly.graph_objects as go
import glob
import os


# ==========================================
# 1. 数据读取 (逻辑不变)
# ==========================================
def load_data(folder_path):
    print("正在读取数据...")
    # 兼容 csv 和 xlsx
    all_files_csv = glob.glob(os.path.join(folder_path, "*.csv"))
    all_files_xlsx = glob.glob(os.path.join(folder_path, "*.xlsx"))
    all_files = all_files_csv + all_files_xlsx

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
        except Exception as e:
            print(f"读取跳过: {e}")
            pass

    if not yearly_data:
        return pd.DataFrame()

    df_final = pd.concat(yearly_data).groupby('Year')['城市平均气温(℃)'].mean().reset_index()
    df_final.columns = ['Year', 'AvgTemp']
    return df_final.sort_values('Year').reset_index(drop=True)


# ==========================================
# 2. 修复版：OWID 风格动态生长图
# ==========================================
def create_owid_style_chart_fixed(df):
    if df.empty:
        print("无数据，请检查路径")
        return

    years = df['Year'].tolist()

    # --- 1. 定义帧 (Frames) ---
    # 每一帧的数据包含：从起始年到该年的所有线条数据(trace0) + 该年的单点数据(trace1)
    frames = []
    for i in range(len(df)):
        year_str = str(years[i])
        curr_df = df.iloc[:i + 1]  # 截取当前历史片段
        last_pt = curr_df.iloc[-1]

        frames.append(go.Frame(
            data=[
                # Trace 0 更新: 线条延伸
                go.Scatter(x=curr_df['Year'], y=curr_df['AvgTemp']),
                # Trace 1 更新: 头部点移动
                go.Scatter(x=[last_pt['Year']], y=[last_pt['AvgTemp']])
            ],
            name=year_str  # 关键：帧的名字必须是字符串格式的年份
        ))

    # --- 2. 初始画面 (Base Data) ---
    start_df = df.iloc[:1]  # 只显示第一年

    fig = go.Figure(
        data=[
            # Trace 0: 历史轨迹线 (初始状态)
            go.Scatter(
                x=start_df['Year'], y=start_df['AvgTemp'],
                mode='lines',
                line=dict(color='#d73027', width=3),
                name='历史轨迹'
            ),
            # Trace 1: 当前年份的点 (初始状态)
            go.Scatter(
                x=start_df['Year'], y=start_df['AvgTemp'],
                mode='markers',
                marker=dict(color='#d73027', size=15, line=dict(color='white', width=2)),
                name='当前年份'
            )
        ],
        frames=frames  # 注入帧数据
    )

    # --- 3. 布局设置 (修复遮挡和交互问题) ---
    fig.update_layout(
        # 标题设置：增加 top margin 防止遮挡
        title=dict(
            text='<b>长沙市气温变化轨迹 (1974-2024)</b><br><span style="font-size:14px;color:#555;">数据来源：气象监测历史数据</span>',
            x=0.05, y=0.96,  # 坐标定位
            xanchor='left',
            yanchor='top',
            font=dict(size=24)
        ),
        margin=dict(t=100, b=50, l=50, r=50),  # 增加顶部边距

        plot_bgcolor='white',
        xaxis=dict(
            range=[min(years) - 1, max(years) + 3],  # 固定范围
            title="年份",
            showgrid=True, gridcolor='#f0f0f0',
            linecolor='#333'
        ),
        yaxis=dict(
            range=[df['AvgTemp'].min() - 1, df['AvgTemp'].max() + 1],
            title="年平均气温 (°C)",
            showgrid=True, gridcolor='#f0f0f0',
            zeroline=False
        ),
        hovermode="x unified",

        # --- 4. 关键：播放按钮控件配置 ---
        updatemenus=[dict(
            type="buttons",
            showactive=False,
            # 将按钮移到底部左侧，避免挡住标题
            x=0.05, y=-0.15,
            xanchor="right", yanchor="top",
            pad=dict(t=0, r=10),
            direction="left",
            buttons=[
                dict(label="▶ 播放",
                     method="animate",
                     args=[None, dict(frame=dict(duration=100, redraw=True),  # redraw=True 确保刷新
                                      fromcurrent=True,
                                      transition=dict(duration=0))]),
                dict(label="❚❚ 暂停",
                     method="animate",
                     args=[[None], dict(frame=dict(duration=0, redraw=False),
                                        mode="immediate",
                                        transition=dict(duration=0))])
            ]
        )],

        # --- 5. 关键：滑动条控件配置 (Slider) ---
        sliders=[dict(
            active=0,
            yanchor="top",
            xanchor="left",
            currentvalue=dict(
                font=dict(size=20),
                prefix="年份: ",
                visible=True,
                xanchor="right"
            ),
            transition=dict(duration=300, easing="cubic-in-out"),
            pad=dict(b=10, t=50),  # 增加padding
            len=0.9, x=0.1, y=0,  # 放在底部

            # 生成滑动条的每一步，必须和 frames 的 name 对应
            steps=[dict(
                label=str(year),
                method="animate",
                args=[[str(year)],  # 这里的名字必须匹配 frames 中的 name
                      dict(frame=dict(duration=300, redraw=True),
                           mode="immediate",
                           transition=dict(duration=300))]
            ) for year in years]
        )]
    )

    output_file = "owid_chart_fixed.html"
    fig.write_html(output_file)
    print(f"✅ 修复完成！请打开生成的文件: {output_file}")


# ==========================================
# 运行
# ==========================================
if __name__ == "__main__":
    folder_path = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024" # <--- 记得改成你的路径
    df = load_data(folder_path)
    if not df.empty:
        create_owid_style_chart_fixed(df)