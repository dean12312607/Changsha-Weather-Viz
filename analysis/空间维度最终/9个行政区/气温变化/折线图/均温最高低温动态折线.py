import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import warnings
import os

# 忽略日期解析警告
warnings.filterwarnings('ignore', category=DeprecationWarning)

# 尝试不同的编码格式读取数据
encodings_to_try = ['gbk', 'gb2312', 'utf-8', 'latin1', 'cp1252']

df = None
for encoding in encodings_to_try:
    try:
        df = pd.read_csv('D:/PythonDrawing/数据计算/行政区气温情况.csv', encoding=encoding)
        print(f"成功使用 {encoding} 编码读取文件")
        break
    except UnicodeDecodeError:
        print(f"{encoding} 编码失败，尝试下一个...")
    except FileNotFoundError:
        print("文件未找到，请检查文件路径")
        break
    except Exception as e:
        print(f"读取文件时出错: {e}")
        break

if df is None:
    print("无法读取文件，请检查文件编码格式")
    # 尝试使用二进制模式读取并检测编码
    import chardet

    with open('D:/PythonDrawing/数据计算/行政区气温情况.csv', 'rb') as f:
        raw_data = f.read(10000)  # 读取前10000字节进行检测
        result = chardet.detect(raw_data)
        print(f"检测到的编码: {result['encoding']}, 置信度: {result['confidence']}")

        # 使用检测到的编码
        try:
            df = pd.read_csv('D:/PythonDrawing/数据计算/行政区气温情况.csv',
                             encoding=result['encoding'])
            print(f"使用检测到的编码 {result['encoding']} 成功读取文件")
        except:
            # 如果还是失败，尝试使用engine参数
            try:
                df = pd.read_csv('D:/PythonDrawing/数据计算/行政区气温情况.csv',
                                 engine='python', encoding=result['encoding'])
                print("使用python引擎成功读取文件")
            except Exception as e:
                print(f"最终读取失败: {e}")
                exit(1)

# 如果列名可能有问题，显示前几行和列名
print("\n数据预览:")
print(df.head())
print("\n列名:")
print(df.columns.tolist())
print("\n数据类型:")
print(df.dtypes)

# 检查数据中是否有奇怪的字符
for col in df.columns:
    print(f"\n列 '{col}' 的样本值:")
    print(df[col].head(3).values)

# 数据清洗和准备
# 检查列名是否包含空格或不可见字符
df.columns = [col.strip() for col in df.columns]

# 重命名列以确保一致性（根据您的数据）
# 如果列名是中文，确保它们是正确的
expected_columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']

# 尝试匹配列名
for i, col in enumerate(df.columns):
    if i < len(expected_columns):
        print(f"列 {i}: '{col}' -> 期望: '{expected_columns[i]}'")
        # 如果列名不匹配，尝试重命名
        if col != expected_columns[i]:
            print(f"  重命名 '{col}' 为 '{expected_columns[i]}'")
            df = df.rename(columns={col: expected_columns[i]})

# 确保数据类型正确
df['年份'] = pd.to_numeric(df['年份'], errors='coerce')
df['年均温'] = pd.to_numeric(df['年均温'], errors='coerce')
df['年平均最高气温'] = pd.to_numeric(df['年平均最高气温'], errors='coerce')
df['年平均最低气温'] = pd.to_numeric(df['年平均最低气温'], errors='coerce')

# 删除任何包含NaN值的行
df = df.dropna()

# 检查处理后的数据
print("\n处理后的数据预览:")
print(df.head())
print(f"\n数据形状: {df.shape}")
print(f"行政区数量: {df['行政区'].nunique()}")

# 获取所有行政区名称
districts = sorted(df['行政区'].unique())
print(f"\n所有行政区: {districts}")

# OurWorldInData风格的颜色
owid_colors = {
    'primary': '#1f77b4',  # 蓝色
    'secondary': '#d62728',  # 红色
    'tertiary': '#2ca02c',  # 绿色
    'background': '#f8f9fa',
    'grid': '#e9ecef',
    'text': '#212529',
    'highlight': '#ff7f0e'
}

# OurWorldInData风格的图表模板
owid_template = {
    'layout': go.Layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family='Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
                  color=owid_colors['text']),
        xaxis=dict(
            showgrid=True,
            gridcolor=owid_colors['grid'],
            linecolor=owid_colors['grid'],
            showline=True,
            mirror=True,
            title_font=dict(size=12),
            tickfont=dict(size=10)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=owid_colors['grid'],
            linecolor=owid_colors['grid'],
            showline=True,
            mirror=True,
            title_font=dict(size=12),
            tickfont=dict(size=10)
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor='rgba(255, 255, 255, 0.8)',
            bordercolor=owid_colors['grid'],
            borderwidth=1
        ),
        margin=dict(l=60, r=30, t=50, b=60),
        hovermode='x unified'
    )
}

# 创建Dash应用
app = dash.Dash(__name__,
                external_stylesheets=[dbc.themes.BOOTSTRAP],
                suppress_callback_exceptions=True)
app.title = "长沙市行政区气温数据分析 - OurWorldInData风格"

# 应用布局
app.layout = dbc.Container([
    # 标题区域
    dbc.Row([
        dbc.Col([
            html.H1("长沙市行政区气温数据分析",
                    style={'color': owid_colors['text'],
                           'fontWeight': '600',
                           'marginTop': '20px',
                           'marginBottom': '10px'}),
            html.P("探索长沙市各行政区1974-2024年的气温变化趋势",
                   style={'color': '#6c757d',
                          'fontSize': '16px',
                          'marginBottom': '30px'})
        ], width=12)
    ]),

    # 控制面板和数据展示区域
    dbc.Row([
        # 左侧控制面板
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("控制面板", className="card-title",
                            style={'color': owid_colors['text'], 'fontWeight': '600'}),

                    # 行政区选择器
                    html.Label("选择行政区:",
                               style={'fontWeight': '500', 'marginTop': '15px', 'marginBottom': '5px'}),
                    dcc.Dropdown(
                        id='district-dropdown',
                        options=[{'label': d, 'value': d} for d in districts],
                        value=districts[0] if len(districts) > 0 else '',  # 默认选择第一个行政区
                        clearable=False,
                        style={'marginBottom': '20px'}
                    ),

                    # 时间范围选择
                    html.Label("选择时间范围:",
                               style={'fontWeight': '500', 'marginBottom': '5px'}),
                    dcc.RangeSlider(
                        id='year-slider',
                        min=int(df['年份'].min()),
                        max=int(df['年份'].max()),
                        value=[int(df['年份'].min()), int(df['年份'].max())],
                        marks={str(year): str(year) for year in
                               range(int(df['年份'].min()), int(df['年份'].max()) + 1, 10)},
                        step=1,
                        tooltip={"placement": "bottom", "always_visible": True}
                    ),

                    # 数据统计信息
                    html.Hr(style={'margin': '25px 0'}),
                    html.H5("数据统计", style={'color': owid_colors['text'], 'fontWeight': '600'}),
                    html.Div(id='stats-container', style={'marginTop': '15px'})
                ])
            ], style={'height': '100%', 'boxShadow': '0 2px 8px rgba(0,0,0,0.1)'})
        ], md=3),

        # 右侧图表区域
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    # 图表标题
                    html.Div([
                        html.H4(id='chart-title', style={'color': owid_colors['text'], 'marginBottom': '5px'}),
                        html.P(id='chart-subtitle', style={'color': '#6c757d', 'fontSize': '14px'})
                    ], style={'marginBottom': '20px'}),

                    # 动态折线图
                    dcc.Graph(id='temperature-chart', style={'height': '500px'}),

                    # 图例说明
                    html.Div([
                        html.Span("图例说明:", style={'fontWeight': '500', 'marginRight': '10px'}),
                        html.Span("📈 年均温",
                                  style={'color': owid_colors['tertiary'], 'marginRight': '20px'}),
                        html.Span("🔥 最高气温",
                                  style={'color': owid_colors['secondary'], 'marginRight': '20px'}),
                        html.Span("🧊 最低气温",
                                  style={'color': owid_colors['primary']})
                    ], style={'marginTop': '20px', 'fontSize': '14px', 'textAlign': 'center'})
                ])
            ], style={'boxShadow': '0 2px 8px rgba(0,0,0,0.1)', 'height': '100%'})
        ], md=9)
    ]),

    # 底部区域
    dbc.Row([
        dbc.Col([
            html.Hr(style={'margin': '30px 0 20px 0'}),
            html.Div([
                html.P("数据来源: 长沙市行政区气温数据 (1974-2024)",
                       style={'color': '#6c757d', 'fontSize': '14px'}),
                html.P("数据更新: 2024年 | 可视化参考: OurWorldInData.org",
                       style={'color': '#6c757d', 'fontSize': '12px', 'marginTop': '5px'})
            ], style={'textAlign': 'center', 'marginBottom': '20px'})
        ])
    ])
], fluid=True, style={'backgroundColor': owid_colors['background'], 'minHeight': '100vh'})


# 回调函数 - 更新图表和统计信息
@app.callback(
    [Output('temperature-chart', 'figure'),
     Output('chart-title', 'children'),
     Output('chart-subtitle', 'children'),
     Output('stats-container', 'children')],
    [Input('district-dropdown', 'value'),
     Input('year-slider', 'value')]
)
def update_chart(selected_district, year_range):
    # 筛选数据
    filtered_df = df[(df['行政区'] == selected_district) &
                     (df['年份'] >= year_range[0]) &
                     (df['年份'] <= year_range[1])].copy()

    # 排序数据
    filtered_df = filtered_df.sort_values('年份')

    # 如果数据为空，返回空图表
    if len(filtered_df) == 0:
        empty_fig = go.Figure()
        empty_fig.update_layout(
            title='无数据',
            xaxis_title='年份',
            yaxis_title='温度 (°C)',
            plot_bgcolor='white',
            paper_bgcolor='white'
        )
        return empty_fig, f"{selected_district}气温变化趋势", "无数据", html.P("无可用数据")

    # 创建图表
    fig = go.Figure(layout=owid_template['layout'])

    # 添加三条折线
    # 1. 年均温 - 绿色
    fig.add_trace(go.Scatter(
        x=filtered_df['年份'],
        y=filtered_df['年均温'],
        mode='lines+markers',
        name='年均温',
        line=dict(color=owid_colors['tertiary'], width=3),
        marker=dict(size=6, color=owid_colors['tertiary']),
        hovertemplate='<b>年份</b>: %{x}<br><b>年均温</b>: %{y:.1f}°C<br>'
    ))

    # 2. 最高气温 - 红色
    fig.add_trace(go.Scatter(
        x=filtered_df['年份'],
        y=filtered_df['年平均最高气温'],
        mode='lines+markers',
        name='最高气温',
        line=dict(color=owid_colors['secondary'], width=2, dash='dash'),
        marker=dict(size=5, color=owid_colors['secondary']),
        hovertemplate='<b>年份</b>: %{x}<br><b>最高气温</b>: %{y:.1f}°C<br>'
    ))

    # 3. 最低气温 - 蓝色
    fig.add_trace(go.Scatter(
        x=filtered_df['年份'],
        y=filtered_df['年平均最低气温'],
        mode='lines+markers',
        name='最低气温',
        line=dict(color=owid_colors['primary'], width=2, dash='dot'),
        marker=dict(size=5, color=owid_colors['primary']),
        hovertemplate='<b>年份</b>: %{x}<br><b>最低气温</b>: %{y:.1f}°C<br>'
    ))

    # 添加阴影区域（最高和最低之间的区域）
    fig.add_trace(go.Scatter(
        x=filtered_df['年份'].tolist() + filtered_df['年份'].tolist()[::-1],
        y=filtered_df['年平均最高气温'].tolist() + filtered_df['年平均最低气温'].tolist()[::-1],
        fill='toself',
        fillcolor='rgba(128, 128, 128, 0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        hoverinfo='skip',
        showlegend=False,
        name='温度范围'
    ))

    # 更新图表布局
    fig.update_layout(
        title='',
        xaxis_title='年份',
        yaxis_title='温度 (°C)',
        xaxis=dict(
            tickmode='linear',
            dtick=5,
            showgrid=True,
            gridcolor=owid_colors['grid'],
            showline=True,
            linecolor=owid_colors['grid']
        ),
        yaxis=dict(
            range=[filtered_df['年平均最低气温'].min() - 1,
                   filtered_df['年平均最高气温'].max() + 1],
            showgrid=True,
            gridcolor=owid_colors['grid'],
            showline=True,
            linecolor=owid_colors['grid']
        ),
        hoverlabel=dict(
            bgcolor='white',
            font_size=12,
            font_family='Inter, sans-serif'
        )
    )

    # 添加趋势线（年均温的线性趋势）
    if len(filtered_df) > 1:
        try:
            # 计算线性趋势
            x = filtered_df['年份'].values
            y = filtered_df['年均温'].values
            z = np.polyfit(x, y, 1)
            p = np.poly1d(z)

            fig.add_trace(go.Scatter(
                x=[x.min(), x.max()],
                y=[p(x.min()), p(x.max())],
                mode='lines',
                name='趋势线',
                line=dict(color=owid_colors['highlight'], width=2, dash='dash'),
                hovertemplate='<b>趋势线</b><br>斜率: %{text}°C/年<br>',
                text=[f'{z[0]:.3f}'],
                showlegend=True
            ))
        except:
            pass  # 如果计算趋势线失败，跳过

    # 创建图表标题和副标题
    chart_title = f"{selected_district}气温变化趋势 ({year_range[0]}-{year_range[1]})"
    chart_subtitle = f"展示年均温、最高气温和最低气温的变化趋势 | 数据点数量: {len(filtered_df)}"

    # 计算统计信息
    try:
        stats = filtered_df.describe()

        # 计算变化率（如果数据足够）
        if len(filtered_df) >= 2:
            temp_change = filtered_df['年均温'].iloc[-1] - filtered_df['年均温'].iloc[0]
            years_span = filtered_df['年份'].iloc[-1] - filtered_df['年份'].iloc[0]
            change_rate = temp_change / years_span if years_span > 0 else 0
        else:
            change_rate = 0

        stats_container = html.Div([
            html.P(f"📊 数据统计 ({selected_district})",
                   style={'fontWeight': '600', 'marginBottom': '10px'}),

            html.Div([
                html.Div([
                    html.P("📈 年均温", style={'fontWeight': '500', 'marginBottom': '2px'}),
                    html.P(f"平均: {stats.loc['mean', '年均温']:.1f}°C", style={'fontSize': '14px'}),
                    html.P(f"范围: {stats.loc['min', '年均温']:.1f} - {stats.loc['max', '年均温']:.1f}°C",
                           style={'fontSize': '14px', 'color': '#6c757d'})
                ], style={'marginBottom': '15px'}),

                html.Div([
                    html.P("🔥 最高气温", style={'fontWeight': '500', 'marginBottom': '2px'}),
                    html.P(f"平均: {stats.loc['mean', '年平均最高气温']:.1f}°C", style={'fontSize': '14px'}),
                    html.P(f"最高: {stats.loc['max', '年平均最高气温']:.1f}°C",
                           style={'fontSize': '14px', 'color': '#6c757d'})
                ], style={'marginBottom': '15px'}),

                html.Div([
                    html.P("🧊 最低气温", style={'fontWeight': '500', 'marginBottom': '2px'}),
                    html.P(f"平均: {stats.loc['mean', '年平均最低气温']:.1f}°C", style={'fontSize': '14px'}),
                    html.P(f"最低: {stats.loc['min', '年平均最低气温']:.1f}°C",
                           style={'fontSize': '14px', 'color': '#6c757d'})
                ]),

                html.Hr(style={'margin': '15px 0'}),

                html.Div([
                    html.P("📅 时间范围", style={'fontWeight': '500', 'marginBottom': '2px'}),
                    html.P(f"起始: {filtered_df['年份'].min()}年", style={'fontSize': '14px'}),
                    html.P(f"结束: {filtered_df['年份'].max()}年", style={'fontSize': '14px'}),
                    html.P(f"跨度: {filtered_df['年份'].max() - filtered_df['年份'].min() + 1}年",
                           style={'fontSize': '14px', 'color': '#6c757d'})
                ]),

                html.Hr(style={'margin': '15px 0'}),

                html.Div([
                    html.P("📊 变化趋势", style={'fontWeight': '500', 'marginBottom': '2px'}),
                    html.P(f"温度变化: {filtered_df['年均温'].iloc[-1] - filtered_df['年均温'].iloc[0]:.2f}°C",
                           style={'fontSize': '14px'}),
                    html.P(f"年均变化率: {change_rate:.3f}°C/年",
                           style={'fontSize': '14px', 'color': '#6c757d'})
                ])
            ])
        ])
    except:
        stats_container = html.P("无法计算统计信息")

    return fig, chart_title, chart_subtitle, stats_container


# 运行应用
if __name__ == '__main__':
    print("=" * 60)
    print("启动交互式气温数据可视化面板...")
    print(f"可访问的行政区: {', '.join(districts)}")
    print(f"数据时间范围: {int(df['年份'].min())} - {int(df['年份'].max())}")
    print("应用将在 http://127.0.0.1:8050 启动")
    print("=" * 60)
    app.run_server(debug=True, port=8050)