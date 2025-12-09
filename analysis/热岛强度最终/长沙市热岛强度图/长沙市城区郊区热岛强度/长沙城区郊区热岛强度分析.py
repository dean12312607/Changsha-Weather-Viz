

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 数据整理
data = {
    '年份': list(range(1988, 2009)),
    '城区': [17.1, 17.2, 17.2, 17.1, 17.2, 17.2, 17.1, 17.2, 17.1, 17.3, 17.1, 17.3, 17.1, 17.2, 17.3, 17.4, 17.4, 17.6, 17.8, 18.1, 18.2],
    '大托': [16.4, 16.5, 16.4, 16.4, 16.5, 16.5, 16.4, 16.4, 16.4, 16.5, 16.4, 16.4, 16.4, 16.4, 16.4, 16.4, 16.4, 16.5, 16.6, 16.8, 16.8],
    '郎梨': [16.3, 16.4, 16.4, 16.3, 16.4, 16.4, 16.3, 16.3, 16.3, 16.4, 16.3, 16.4, 16.3, 16.3, 16.3, 16.4, 16.4, 16.5, 16.5, 16.7, 16.7],
    '望城': [16.3, 16.4, 16.4, 16.4, 16.4, 16.4, 16.3, 16.3, 16.3, 16.4, 16.3, 16.4, 16.3, 16.3, 16.3, 16.4, 16.4, 16.5, 16.5, 16.7, 16.7]
}

df = pd.DataFrame(data)

# 计算温差（热岛效应强度）
df['大托温差'] = df['城区'] - df['大托']
df['郎梨温差'] = df['城区'] - df['郎梨']
df['望城温差'] = df['城区'] - df['望城']

# 颜色配置 - 根据要求修改图1颜色
colors = {
    '城区': '#c40018',      # 改为指定颜色
    '大托': '#fbac91',      # 改为指定颜色  
    '郎梨': '#3fc1c9',      # 改为指定颜色
    '望城': '#364f6b'       # 改为指定颜色
}

# 图2大托温差颜色
大托温差颜色 = '#bb2253'

# 图4颜色配置 - 使用指定的新颜色
图4城区颜色 = '#B71C1C'    # 红色
图4郊区颜色 = '#22559c'    # 蓝色

# 创建主图（2行2列）
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=('🏆 各区域温度排名（横向柱状图）', '🔥 城市热岛效应强度（温差）', 
                   '📡 各区域温度雷达图', '📈 城区与郊区温度变化（堆叠面积图）'),
    specs=[[{"type": "bar"}, {"type": "scatter"}],
           [{"type": "scatterpolar"}, {"type": "scatter"}]],
    vertical_spacing=0.15,
    horizontal_spacing=0.15
)

# 1. 横向柱状图 - 带排名功能（使用新颜色）
year_index = 0  # 从1988年开始
locations = ['城区', '大托', '郎梨', '望城']

# 获取当前年份各区域温度并排序
current_temps = {loc: df[loc].iloc[year_index] for loc in locations}
sorted_locations = sorted(current_temps.items(), key=lambda x: x[1], reverse=True)

# 添加柱状图，按温度从高到低排序
for i, (loc, temp) in enumerate(sorted_locations):
    rank = i + 1
    
    fig.add_trace(
        go.Bar(
            y=[f"{rank}. {loc}"],
            x=[temp],
            name=loc,
            orientation='h',
            marker_color=colors[loc],
            text=f"{temp:.1f}°C",
            textposition='outside',
            textfont=dict(size=12, color='black'),
            hovertemplate=f'<b>{loc}</b><br>排名: {rank}<br>温度: {temp:.1f}°C<br>年份: {df["年份"].iloc[year_index]}<extra></extra>'
        ),
        row=1, col=1
    )

# 2. 热岛效应图（温差）
# 大托温差使用指定颜色
fig.add_trace(
    go.Scatter(
        x=df['年份'], y=df['大托温差'],
        name='大托温差',
        line=dict(width=3, dash='dash', color=大托温差颜色),  # 使用指定颜色
        marker=dict(size=8, color=大托温差颜色),
        hovertemplate='<b>大托温差</b><br>年份: %{x}<br>温差: %{y:.2f}°C<extra></extra>'
    ),
    row=1, col=2
)

# 郎梨温差和望城温差使用原有颜色
for location, suffix in [('郎梨', '郎梨温差'), ('望城', '望城温差')]:
    fig.add_trace(
        go.Scatter(
            x=df['年份'], y=df[suffix],
            name=f'{location}温差',
            line=dict(width=3, dash='dash'),
            marker=dict(size=8, color=colors[location]),
            hovertemplate=f'<b>{location}温差</b><br>年份: %{{x}}<br>温差: %{{y:.2f}}°C<extra></extra>'
        ),
        row=1, col=2
    )

# 3. 雷达图 - 显示各区域温度对比
categories = ['城区', '大托', '郎梨', '望城']

# 为了雷达图闭合，需要重复第一个值
r_values = [df[loc].iloc[year_index] for loc in categories] + [df[categories[0]].iloc[year_index]]

fig.add_trace(
    go.Scatterpolar(
        r=r_values,
        theta=categories + [categories[0]],  # 闭合雷达图
        fill='toself',
        name=f"{df['年份'].iloc[year_index]}年",
        line=dict(color='#c40018', width=3),
        marker=dict(size=8, color='white', line=dict(width=2, color='#c40018')),
        hovertemplate='<b>%{theta}</b><br>温度: %{r:.1f}°C<br>年份: %{customdata[0]}<extra></extra>',
        customdata=[[df['年份'].iloc[year_index]] * 5],
        fillcolor='rgba(255, 87, 34, 0.2)'
    ),
    row=2, col=1
)

# 添加参考线（平均温度）
avg_temp = df[['城区', '大托', '郎梨', '望城']].iloc[year_index].mean()
fig.add_trace(
    go.Scatterpolar(
        r=[avg_temp] * 5,  # 5个点形成圆环
        theta=categories + [categories[0]],
        name='平均温度',
        line=dict(color='gray', width=2, dash='dot'),
        hoverinfo='skip',
        showlegend=True
    ),
    row=2, col=1
)

# 4. 堆叠面积图 - 显示城区和郊区温度变化
df_area = df.copy()
df_area['郊区平均'] = df_area[['大托', '郎梨', '望城']].mean(axis=1)

# 先画郊区（底层）
fig.add_trace(
    go.Scatter(
        x=df_area['年份'],
        y=df_area['郊区平均'],
        name='郊区平均',
        mode='lines',
        fill='tozeroy',  # 从0开始填充
        line=dict(color=图4郊区颜色, width=3),  # 使用#1976D2蓝色
        fillcolor='rgba(34, 85, 156, 0.9)',  # #1976D2的RGBA格式，透明度0.7
        hovertemplate='<b>郊区平均</b><br>年份: %{x}<br>温度: %{y:.1f}°C<extra></extra>'
    ),
    row=2, col=2
)

# 再画城区（上层）
fig.add_trace(
    go.Scatter(
        x=df_area['年份'],
        y=df_area['城区'],
        name='城区',
        mode='lines',
        fill='tonexty',  # 填充到前一个轨迹
        line=dict(color=图4城区颜色, width=3),  # 使用#D32F2F红色
        fillcolor='rgba(183, 28, 28, 0.9)',  # #D32F2F的RGBA格式，透明度0.7
        hovertemplate='<b>城区</b><br>年份: %{x}<br>温度: %{y:.1f}°C<extra></extra>'
    ),
    row=2, col=2
)

# 更新布局
fig.update_layout(
    title=dict(
        text='🌆 长沙市城市热岛效应动态分析 (1988-2008)',
        x=0.5,
        font=dict(size=24, color='#2C3E50'),
        xanchor='center'
    ),
    template='plotly_white',
    height=900,
    showlegend=True,
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="center",
        x=0.5,
        font=dict(size=10)
    ),
    font=dict(family="Arial, sans-serif", size=12),
    plot_bgcolor='rgba(240,240,240,0.1)',
    paper_bgcolor='white'
)

# 更新坐标轴
fig.update_xaxes(title_text="温度 (°C)", row=1, col=1, range=[15.5, 19])
fig.update_yaxes(title_text="区域排名", row=1, col=1)
fig.update_xaxes(title_text="年份", row=1, col=2)
fig.update_yaxes(title_text="温差 (°C)", row=1, col=2, range=[0, 1.5])

# 更新堆叠面积图坐标轴 - 修改纵坐标范围为15.5到19
fig.update_xaxes(
    title_text="年份", 
    row=2, col=2,
    tickmode='array',
    tickvals=[1988, 1990, 1992, 1994, 1996, 1998, 2000, 2002, 2004, 2006, 2008],
    tickangle=0
)
fig.update_yaxes(
    title_text="温度 (°C)", 
    row=2, col=2, 
    range=[15.5, 19],  # 修改为15.5到19
    dtick=0.5
)

# 更新雷达图布局 - 初始旋转45度
fig.update_polars(
    radialaxis=dict(
        visible=True,
        range=[15.5, 19],
        tickfont=dict(size=10),
        gridcolor='lightgray'
    ),
    angularaxis=dict(
        gridcolor='lightgray',
        linecolor='gray',
        rotation=45
    ),
    bgcolor='rgba(240, 240, 240, 0.3)',
    row=2, col=1
)

# 添加注释
fig.add_annotation(
    text="数据来源：长沙市气象局 | 可视化：热岛效应分析 | 点击播放按钮查看动态变化",
    xref="paper", yref="paper",
    x=0.5, y=-0.08,
    showarrow=False,
    font=dict(size=10, color="gray"),
    xanchor="center"
)

# ========== 创建动画帧 ==========
frames = []

for k in range(len(df)):
    year = df['年份'].iloc[k]
    
    # 当前年份各区域温度并排序
    current_temps = {loc: df[loc].iloc[k] for loc in locations}
    sorted_locations = sorted(current_temps.items(), key=lambda x: x[1], reverse=True)
    
    # 当前郊区平均温度
    current_suburb_avg = df[['大托', '郎梨', '望城']].iloc[k].mean()
    
    # 创建帧数据
    frame_data = []
    
    # 1. 横向柱状图数据 (traces 0-3)
    for i, (loc, temp) in enumerate(sorted_locations):
        frame_data.append(
            go.Bar(
                y=[f"{i+1}. {loc}"],
                x=[temp],
                orientation='h',
                marker_color=colors[loc]
            )
        )
    
    # 2. 温差折线图数据 (traces 4-6)
    # 大托温差
    frame_data.append(
        go.Scatter(
            x=df['年份'][:k+1],
            y=df['大托温差'][:k+1]
        )
    )
    # 郎梨温差
    frame_data.append(
        go.Scatter(
            x=df['年份'][:k+1],
            y=df['郎梨温差'][:k+1]
        )
    )
    # 望城温差
    frame_data.append(
        go.Scatter(
            x=df['年份'][:k+1],
            y=df['望城温差'][:k+1]
        )
    )
    
    # 3. 雷达图数据 (traces 7-8)
    radar_r_values = [df[loc].iloc[k] for loc in categories] + [df[categories[0]].iloc[k]]
    frame_data.append(
        go.Scatterpolar(
            r=radar_r_values,
            theta=categories + [categories[0]]
        )
    )
    
    current_avg_temp = df[['城区', '大托', '郎梨', '望城']].iloc[k].mean()
    frame_data.append(
        go.Scatterpolar(
            r=[current_avg_temp] * 5,
            theta=categories + [categories[0]]
        )
    )
    
    # 4. 堆叠面积图数据 (traces 9-10)
    # 注意顺序：先郊区后城区
    suburb_avg_series = df[['大托', '郎梨', '望城']].iloc[:k+1].mean(axis=1)
    frame_data.append(
        go.Scatter(
            x=df['年份'][:k+1],
            y=suburb_avg_series
        )
    )
    
    frame_data.append(
        go.Scatter(
            x=df['年份'][:k+1],
            y=df['城区'][:k+1]
        )
    )
    
    frame = go.Frame(
        data=frame_data,
        name=str(year)
    )
    frames.append(frame)

fig.frames = frames

# 添加播放按钮
fig.update_layout(
    updatemenus=[
        dict(
            type="buttons",
            showactive=False,
            buttons=[
                dict(
                    label="▶️ 播放动画",
                    method="animate",
                    args=[
                        None, 
                        {
                            "frame": {"duration": 500, "redraw": True},
                            "fromcurrent": True, 
                            "transition": {"duration": 200}
                        }
                    ]
                ),
                dict(
                    label="⏸️ 暂停",
                    method="animate",
                    args=[
                        [None], 
                        {
                            "frame": {"duration": 0, "redraw": False},
                            "mode": "immediate",
                            "transition": {"duration": 0}
                        }
                    ]
                ),
                dict(
                    label="⏪ 重置",
                    method="animate",
                    args=[
                        [0], 
                        {
                            "frame": {"duration": 300, "redraw": True},
                            "transition": {"duration": 200},
                            "mode": "immediate"
                        }
                    ]
                )
            ],
            x=0.1, y=0, xanchor="right", yanchor="bottom"
        )
    ]
)

# 添加进度条
fig.update_layout(
    sliders=[{
        "active": 0,
        "yanchor": "top",
        "xanchor": "left",
        "currentvalue": {
            "font": {"size": 16},
            "prefix": "年份: ",
            "visible": True,
            "xanchor": "right"
        },
        "transition": {"duration": 300},
        "pad": {"b": 10, "t": 50},
        "len": 0.9,
        "x": 0.1,
        "y": 0,
        "steps": [
            {
                "args": [
                    [str(year)],
                    {
                        "frame": {"duration": 300, "redraw": True},
                        "transition": {"duration": 200},
                        "mode": "immediate"
                    }
                ],
                "label": str(year),
                "method": "animate"
            }
            for year in df['年份']
        ]
    }]
)

# 显示图表
print("正在生成图表...")
fig.show()

# 保存为HTML文件
fig.write_html("长沙热岛效应动态分析_雷达图.html")

print("\n" + "="*50)
print("图表已生成并保存为: '长沙热岛效应动态分析_雷达图.html'")
print("\n图4修改说明:")
print("1. 🎨 颜色修改:")
print("   - 郊区平均颜色: #1976D2 (Material Design蓝色)")
print("   - 城区颜色: #D32F2F (Material Design红色)")
print("2. 📏 纵坐标范围: 从16-19改为15.5-19")
print("3. 🔄 其他设置保持不变:")
print("   - 图1颜色: 城区-#c40018, 大托-#fbac91, 郎梨-#3fc1c9, 望城-#364f6b")
print("   - 图2大托温差颜色: #bb2253")
print("   - 图3雷达图旋转角度: 45度")
print("   - 动画功能: 支持播放/暂停/重置")
print("="*50)

