import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# 数据准备
years = list(range(1988, 2009))
uhi_intensity = [0.76, 0.76, 0.8, 0.76, 0.76, 0.76, 0.76, 0.86, 0.76, 0.86, 
                 0.8, 0.9, 0.8, 0.86, 0.96, 1.0, 1.0, 1.1, 1.26, 1.36, 1.46]

# 创建数据框
df = pd.DataFrame({
    'Year': years,
    'UHI_Intensity': uhi_intensity,
    'Color': ['#1f77b4'] * len(years)  # 统一的蓝色
})

# 创建动态图表
fig = go.Figure()

# 添加轨迹
fig.add_trace(go.Scatter(
    x=df['Year'],
    y=df['UHI_Intensity'],
    mode='lines+markers',
    line=dict(color='#2E86AB', width=4, shape='spline'),
    marker=dict(size=8, color='#A23B72', symbol='circle', line=dict(width=2, color='white')),
    name='热岛强度'
))

# 添加逐年动画帧
frames = []
for i, year in enumerate(years):
    frame = go.Frame(
        name=str(year),
        data=[
            go.Scatter(
                x=df['Year'][:i+1],
                y=df['UHI_Intensity'][:i+1],
                mode='lines+markers',
                line=dict(color='#2E86AB', width=4, shape='spline'),
                marker=dict(
                    size=[10 if x == year else 8 for x in df['Year'][:i+1]],
                    color=['#F18F01' if x == year else '#A23B72' for x in df['Year'][:i+1]],
                    symbol='circle',
                    line=dict(width=2, color='white')
                )
            )
        ],
        layout=go.Layout(
            title=f"长沙市热岛强度年变化 (1988-{year})",
            annotations=[dict(
                x=year, y=df['UHI_Intensity'][i],
                xref="x", yref="y",
                text=f"长沙市热岛强度: {year}年 {df['UHI_Intensity'][i]:.2f}°C",  # 修改为"热岛强度: 年份年 数值°C"
                showarrow=True,
                arrowhead=2,
                arrowsize=1,
                arrowwidth=2,
                arrowcolor="#F18F01",
                ax=0, ay=-40,
                bgcolor="rgba(255,255,255,0.8)",
                bordercolor="#F18F01",
                borderwidth=2
            )]
        )
    )
    frames.append(frame)

fig.frames = frames

# 布局设置
fig.update_layout(
    title=dict(
        text="长沙市热岛强度年变化 (1988-2008)",
        x=0.5,
        font=dict(size=24, color='#2C3E50', family="Arial Black")
    ),
    xaxis=dict(
        title=dict(text="年份", font=dict(size=16, color='#2C3E50')),
        tickmode='array',
        tickvals=years,
        ticktext=[str(y) for y in years],
        gridcolor='lightgray',
        gridwidth=1,
        range=[1987, 2009]
    ),
    yaxis=dict(
        title=dict(text="热岛强度 (°C)", font=dict(size=16, color='#2C3E50')),
        gridcolor='lightgray',
        gridwidth=1,
        range=[0.7, 1.6]
    ),
    plot_bgcolor='rgba(255,255,255,0)',  # 透明底色
    paper_bgcolor='white',
    font=dict(family="Arial"),
    hovermode='x unified',
    width=1000,
    height=600,
    showlegend=False,
    updatemenus=[dict(
        type="buttons",
        buttons=[
            dict(
                label="播放",
                method="animate",
                args=[None, {"frame": {"duration": 800, "redraw": True}, 
                            "fromcurrent": True, "transition": {"duration": 300}}]
            ),
            dict(
                label="暂停",
                method="animate",
                args=[[None], {"frame": {"duration": 0, "redraw": True}, 
                              "mode": "immediate", "transition": {"duration": 0}}]
            )
        ],
        direction="left",
        pad={"r": 10, "t": 10},
        showactive=False,
        x=0.1,
        y=-0.15,  # 下移按钮位置
        xanchor="right",
        yanchor="top"
    )]
)

# 添加趋势线注释
fig.add_annotation(
    x=0.02, y=0.98,
    xref="paper", yref="paper",
    text="趋势: 1998年后热岛强度显著上升",
    showarrow=False,
    bgcolor="rgba(255,255,255,0.9)",
    bordercolor="#2C3E50",
    borderwidth=1,
    font=dict(size=12, color="#2C3E50")
)

# 显示图表
fig.show()

# 保存为HTML文件以便分享
fig.write_html("changsha_uhi_animation.html")

