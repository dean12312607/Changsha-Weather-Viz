import pandas as pd
import plotly.graph_objects as go
import os
import glob


# ==========================================
# 1. 文件夹读取函数 (保持你原来的，不需要改)
# ==========================================
# (为了方便你直接复制运行，我还是把读取函数也贴在这里)
def load_all_files_from_folder(folder_path):
    print(f"📂 正在扫描文件夹: {folder_path}")
    if not os.path.exists(folder_path): return pd.DataFrame()

    # 兼容两种斜杠写法
    files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.csv"))

    df_list = []
    for f in files:
        try:
            df = pd.read_excel(f) if f.endswith('.xlsx') else pd.read_csv(f)
            if '日期' in df.columns and '城市平均气温(℃)' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'])
                temp = df[['日期', '城市平均气温(℃)']].copy()
                temp['Year'] = temp['日期'].dt.year
                temp['Month'] = temp['日期'].dt.month
                df_list.append(temp)
        except:
            pass

    if not df_list: return pd.DataFrame()

    full = pd.concat(df_list, ignore_index=True)
    monthly = full.groupby(['Year', 'Month'])['城市平均气温(℃)'].mean().reset_index()
    monthly.columns = ['Year', 'Month', 'AvgTemp']
    return monthly.sort_values(['Year', 'Month'])


# ==========================================
# 2. 修复版：增强螺旋图 (create_enhanced_spiral)
# ==========================================
def create_enhanced_spiral(df):
    if df.empty: return

    start_year = df['Year'].min()
    end_year = df['Year'].max()

    # 半径计算
    df['r_val'] = (df['Year'] - start_year) + (df['Month'] - 0.5) / 12.0
    df['theta_val'] = (df['Month'] - 1) * 30

    years = df['Year'].unique()
    frames = []

    # 修复点：colorbar 的 title 写法
    # 旧版：title="文字", titleside="right" (已报错)
    # 新版：title=dict(text="文字", side="right")

    colorbar_settings = dict(
        title=dict(text="<b>月均温</b>", side="right"),  # <--- 修正了这里
        x=1.15,
        ticksuffix="°C"
    )

    # 动画帧制作
    for i in range(len(years)):
        curr_year = years[i]
        sub_df = df[df['Year'] <= curr_year]

        frames.append(go.Frame(data=[go.Scatterpolar(
            r=sub_df['r_val'], theta=sub_df['theta_val'],
            mode='markers+lines',
            line=dict(color='#ccc', width=0.5),
            marker=dict(
                color=sub_df['AvgTemp'], colorscale='RdBu_r',
                cmin=df['AvgTemp'].min(), cmax=df['AvgTemp'].max(),
                size=6, showscale=True,
                colorbar=colorbar_settings  # 使用修正后的配置
            ),
            text=sub_df.apply(lambda r: f"<b>{int(r['Year'])}年{int(r['Month'])}月</b><br>气温: {r['AvgTemp']:.1f}°C",
                              axis=1),
            hoverinfo='text'
        )], name=str(curr_year)))

    # 初始画面
    first_year = df[df['Year'] == start_year]

    fig = go.Figure(
        data=[go.Scatterpolar(
            r=first_year['r_val'], theta=first_year['theta_val'],
            mode='markers+lines', line=dict(color='#ccc', width=0.5),
            marker=dict(
                color=first_year['AvgTemp'], colorscale='RdBu_r',
                cmin=df['AvgTemp'].min(), cmax=df['AvgTemp'].max(),
                size=6, showscale=True,
                colorbar=colorbar_settings  # 使用修正后的配置
            )
        )],
        frames=frames
    )

    # 布局设置
    max_idx = df['AvgTemp'].idxmax()
    max_row = df.iloc[max_idx]

    fig.update_layout(
        title=dict(
            text=f"<b>长沙气温时间螺旋 ({start_year}-{end_year})</b><br>"
                 f"<span style='font-size:12px; color:#777'>1. 由内向外=时间流逝 | 2. 颜色越红=气温越高</span>",
            y=0.95, x=0.05, xanchor='left'
        ),
        polar=dict(
            radialaxis=dict(visible=True, range=[0, df['r_val'].max() + 2], showticklabels=False, showline=False,
                            gridcolor='#f0f0f0'),
            angularaxis=dict(
                direction="clockwise", rotation=90,
                tickmode="array", tickvals=list(range(0, 360, 30)),
                ticktext=['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'],
                tickfont=dict(size=12, color='#333')
            ),
            bgcolor='white'
        ),
        # 添加注释
        annotations=[
            dict(
                text=f"历史最高: {max_row['AvgTemp']:.1f}°C\n({int(max_row['Year'])}年{int(max_row['Month'])}月)",
                x=0.5, y=-0.08, xref='paper', yref='paper',
                showarrow=False, font=dict(color='#d32f2f', size=14, family="Arial Black")
            )
        ],
        updatemenus=[dict(
            type="buttons", showactive=False, x=0.05, y=0.1,
            buttons=[dict(label="▶ 播放演变", method="animate",
                          args=[None, dict(frame=dict(duration=80, redraw=True), fromcurrent=True)])]
        )],
        sliders=[dict(
            steps=[dict(method='animate', args=[[str(y)], dict(mode='immediate', frame=dict(duration=0, redraw=True))],
                        label=str(y)) for y in years],
            currentvalue=dict(prefix="当前年份: ", font=dict(size=20,color="red")),
            pad=dict(t=30), len=0.9, x=0.05
        )]
    )

    fig.write_html("enhanced_spiral_fixed.html")
    print(f"✅ 修复完成！易读版螺旋图已生成: enhanced_spiral_fixed.html")


# ==========================================
# 3. 运行入口
# ==========================================
if __name__ == "__main__":
    # 你的路径（根据你报错信息里的路径直接填好了）
    folder_path = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024"

    df = load_all_files_from_folder(folder_path)
    if not df.empty:
        create_enhanced_spiral(df)