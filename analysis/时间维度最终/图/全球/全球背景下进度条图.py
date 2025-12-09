import pandas as pd
import plotly.graph_objects as go
import os
import glob


# ==========================================
# 1. & 2. 数据读取部分 (保持你原有的逻辑不变)
# ==========================================
# ... (此处省略 load_changsha_data 和 load_global_data 代码，请直接复制你之前的) ...
# 为了代码完整运行，请确保你已经定义了这两个函数，或者把之前的代码拼贴在这里。
def load_changsha_data(folder_path):
    # (为了节省篇幅，这里简写，请使用之前能读取成功的那个函数)
    print("正在加载长沙数据...")
    if not os.path.exists(folder_path): return pd.DataFrame()
    files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.csv"))
    df_list = []
    for f in files:
        try:
            if "全球" in f: continue
            df = pd.read_excel(f) if f.endswith('.xlsx') else pd.read_csv(f)
            if '日期' in df.columns and '城市平均气温(℃)' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'])
                df['Year'] = df['日期'].dt.year
                grp = df.groupby('Year')['城市平均气温(℃)'].mean().reset_index()
                df_list.append(grp)
        except:
            pass
    if not df_list: return pd.DataFrame()
    full = pd.concat(df_list).groupby('Year')['城市平均气温(℃)'].mean().reset_index()
    full.columns = ['Year', 'Changsha_Temp']
    return full.sort_values('Year')


# ==========================================
# 2. 全球数据读取 (保持不变)
# ==========================================
def load_global_data(file_path):
    # (保持不变，请使用之前的逻辑)
    print("正在加载全球数据...")
    if not os.path.exists(file_path): return pd.DataFrame()
    for enc in ['utf-8', 'gbk', 'gb18030']:
        try:
            df = pd.read_csv(file_path, header=1, encoding=enc)
            df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
            target_col = next((c for c in df.columns if 'J-D' in c), df.columns[13])
            df['Global_Anomaly'] = pd.to_numeric(df[target_col], errors='coerce')
            df = df.dropna(subset=['Year', 'Global_Anomaly'])
            return df[['Year', 'Global_Anomaly']].sort_values('Year')
        except:
            continue
    return pd.DataFrame()


# ==========================================
# 3. OWID 风格绘制函数
# ==========================================
def create_owid_style_chart(df_c, df_g):
    print("🎨 正在绘制 OWID 风格图表...")

    # --- 数据处理 (保持不变) ---
    df = pd.merge(df_c, df_g, on='Year', how='inner')
    base_years = df[(df['Year'] >= 1974) & (df['Year'] <= 1980)]
    c_baseline = base_years['Changsha_Temp'].mean()
    g_baseline = base_years['Global_Anomaly'].mean()

    # 5年滑动平均，让动画如丝般顺滑
    df['C_Warming'] = (df['Changsha_Temp'] - c_baseline).rolling(window=5, min_periods=1).mean()
    df['G_Warming'] = (df['Global_Anomaly'] - g_baseline).rolling(window=5, min_periods=1).mean()
    years = df['Year'].tolist()

    # --- OWID 风格配色与参数 ---
    # 长沙用醒目的砖红色，全球用中性的石板灰蓝
    color_changsha = '#d1495b'
    color_global = '#2e3d49'
    bar_width = 0.35  # <--- 关键修改：让条形变细 (0-1之间)

    # 字体配置 (优先使用系统自带的高级无衬线字体)
    font_family = "Arial, Helvetica, sans-serif"

    # --- 制作动画帧 ---
    frames = []
    for y in years:
        row = df[df['Year'] == y].iloc[0]
        val_c = row['C_Warming']
        val_g = row['G_Warming']

        frames.append(go.Frame(
            data=[
                go.Bar(
                    x=[val_g, val_c],
                    y=['<b>Global</b><br><span style="font-size:12px;color:grey">全球平均</span>',
                       '<b>Changsha</b><br><span style="font-size:12px;color:grey">长沙市</span>'],  # 双语标签
                    orientation='h',
                    marker=dict(
                        color=[color_global, color_changsha],
                        line=dict(width=0),  # 去掉边框，看起来更扁平
                        opacity=0.9
                    ),
                    width=[bar_width, bar_width],  # 设置宽度
                    text=[f"{val_g:+.2f}°C", f"{val_c:+.2f}°C"],
                    textposition='outside',
                    textfont=dict(family=font_family, size=14, color="#333"),
                    cliponaxis=False  # 防止文字被坐标轴切断
                )
            ],
            layout=go.Layout(
                # 背景的大年份水印
                annotations=[dict(
                    text=str(int(y)),
                    x=0.95, y=0.05,
                    xref='paper', yref='paper',
                    showarrow=False,
                    font=dict(family=font_family, size=100, color="rgba(0,0,0,0.05)")  # 极淡的灰色
                )]
            ),
            name=str(y)
        ))

    # --- 初始画面 ---
    start_row = df.iloc[0]
    fig = go.Figure(
        data=[go.Bar(
            x=[start_row['G_Warming'], start_row['C_Warming']],
            y=['<b>Global</b>', '<b>Changsha</b>'],
            orientation='h',
            marker=dict(color=[color_global, color_changsha], line=dict(width=0)),
            width=[bar_width, bar_width],
            text=[f"{start_row['G_Warming']:+.2f}°C", f"{start_row['C_Warming']:+.2f}°C"],
            textposition='outside'
        )],
        frames=frames
    )

    # --- OWID 风格布局 (核心) ---
    fig.update_layout(
        # 1. 标题左对齐，带副标题
        title=dict(
            text="<b>长沙与全球气温距平对比 (1974-2024)</b><br>"
                 "<span style='font-size:14px; color:#555;'>相对于 1974-1980 年平均水平的变化幅度 (5年移动平均)</span>",
            x=0.02,  # 靠左
            y=0.95,
            font=dict(family=font_family, size=22, color="#333")
        ),

        # 2. 纯白背景，极简坐标轴
        paper_bgcolor='white',
        plot_bgcolor='white',

        xaxis=dict(
            range=[-1.0, 2.5],  # 固定范围，防止抖动
            showgrid=True,
            gridcolor='#e6e6e6',  # 极细的浅灰网格
            gridwidth=1,
            griddash='dot',  # 虚线网格
            zeroline=True,
            zerolinecolor='#333',  # 0轴稍微明显一点
            zerolinewidth=1,
            tickfont=dict(family=font_family, size=12, color="#666"),
            title=dict(text="气温距平 / Temperature Anomaly (°C)", font=dict(size=12, color="#888")),
            side='top'  # 刻度放到上面，更符合现代图表习惯
        ),

        yaxis=dict(
            autorange="reversed",  # 全球在下，长沙在上（或反之，看你喜好）
            showgrid=False,
            showticklabels=True,
            tickfont=dict(family=font_family, size=14, color="#333")
        ),

        # 3. 播放控件美化
        updatemenus=[dict(
            type="buttons",
            showactive=False,
            x=0.02, y=-0.15,  # 放到底部左侧
            xanchor='left',
            pad=dict(t=10, r=10),
            buttons=[
                dict(label="▶ Play",
                     method="animate",
                     args=[None, dict(frame=dict(duration=150, redraw=True), fromcurrent=True)]),  # 稍微调快了一点点流畅度
                dict(label="|| Pause",
                     method="animate",
                     args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")])
            ],
            bgcolor="#f8f9fa",  # 按钮背景灰
            bordercolor="#dee2e6",
            borderwidth=1
        )],

        sliders=[dict(
            steps=[dict(method='animate',
                        args=[[str(y)], dict(mode='immediate', frame=dict(duration=0, redraw=True))],
                        label=str(y)) for y in years],
            currentvalue=dict(visible=False),  # 隐藏Slider上面的文字，因为背景里已经有大水印了
            len=0.9,  # slider长度
            x=0.05,
            pad=dict(t=20),
            activebgcolor=color_changsha,  # 滑块颜色
            bgcolor="#e6e6e6",
            bordercolor="#e6e6e6"
        )],

        margin=dict(l=150, r=50, t=100, b=100)  # 调整边距以适应左侧长标签
    )

    output_file = "owid_style_race.html"
    fig.write_html(output_file)
    print(f"✅ OWID 风格图表已生成: {output_file}")


# ==========================================
# 4. 运行入口
# ==========================================
if __name__ == "__main__":
    # 请填入你的真实路径
    path_c = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\changsha_real_stations_temperature_1974_2024"
    path_g = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\GLB.Ts+dSST (3).csv"

    # 假设你已经有这两个函数在上方定义了
    df_c = load_changsha_data(path_c)
    df_g = load_global_data(path_g)

    if not df_c.empty and not df_g.empty:
        create_owid_style_chart(df_c, df_g)
    else:
        print("❌ 数据加载失败，请检查路径")