import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import os
import warnings

warnings.filterwarnings('ignore')


class ChangshaHorizonChart:
    def __init__(self, csv_file_path):
        """
        初始化长沙地平线图类
        """
        self.csv_file_path = csv_file_path
        self.districts = ['芙蓉区', '天心区', '岳麓区', '开福区', '雨花区', '望城区', '长沙县', '宁乡市', '浏阳市']

        # 自定义RdBu_r颜色映射 - 3种蓝色和3种红色
        self.colors = [
            '#2166ac',  # 深蓝
            '#67a9cf',  # 中蓝
            '#d1e5f0',  # 浅蓝
            '#fddbc7',  # 浅红
            '#ef8a62',  # 中红
            '#b2182b'  # 深红
        ]

    def load_data_from_csv(self):
        """
        从CSV文件读取升温速率数据
        """
        print("正在从CSV文件读取升温速率数据...")

        try:
            df = pd.read_csv(self.csv_file_path, encoding='utf-8-sig')
            print(f"成功读取数据，共{len(df)}行")
            print(f"数据列: {df.columns.tolist()}")

            # 检查数据列名
            if '升温速率' in df.columns and '行政区' in df.columns and '年份' in df.columns:
                # 重命名列以确保一致性
                df = df.rename(columns={'升温速率': 'warming_rate', '行政区': 'district', '年份': 'year'})
            elif 'warming_rate' in df.columns and 'district' in df.columns and 'year' in df.columns:
                # 已经是英文列名
                pass
            else:
                print("错误: CSV文件必须包含'升温速率'、'行政区'、'年份'列")
                return pd.DataFrame()

            # 过滤有效数据
            df = df.dropna(subset=['warming_rate'])
            df = df[df['district'].isin(self.districts)]

            print(f"处理后数据量: {len(df)}行")
            print(f"年份范围: {df['year'].min()} - {df['year'].max()}")
            print(f"升温速率范围: {df['warming_rate'].min():.4f} - {df['warming_rate'].max():.4f}")

            return df

        except Exception as e:
            print(f"读取CSV文件时出错: {e}")
            return pd.DataFrame()

    def create_horizon_chart_data(self, df, num_bands=6):
        """
        准备地平线图数据
        num_bands: 分层数量，6层（3蓝3红）
        """
        print("准备地平线图数据...")

        # 计算全局的升温速率范围
        min_rate = df['warming_rate'].min()
        max_rate = df['warming_rate'].max()

        # 确保0点在中间
        abs_max = max(abs(min_rate), abs(max_rate))
        min_rate = -abs_max
        max_rate = abs_max

        print(f"调整后的升温速率范围: {min_rate:.4f} - {max_rate:.4f}")

        # 创建6个分层（3个负值层，3个正值层）
        negative_bands = np.linspace(min_rate, 0, 4)  # 3个负值区间
        positive_bands = np.linspace(0, max_rate, 4)  # 3个正值区间

        bands = list(negative_bands) + list(positive_bands[1:])  # 合并，去掉重复的0

        horizon_data = []

        for district in self.districts:
            district_data = df[df['district'] == district].sort_values('year')

            if not district_data.empty:
                # 为每个年份数据分配分层和颜色
                for _, row in district_data.iterrows():
                    rate = row['warming_rate']

                    # 确定数据属于哪个分层
                    band_level = -1
                    for i in range(len(bands) - 1):
                        if bands[i] <= rate < bands[i + 1]:
                            band_level = i
                            break

                    # 处理边界情况
                    if band_level == -1 and rate == bands[-1]:
                        band_level = len(bands) - 2

                    horizon_data.append({
                        'year': row['year'],
                        'district': district,
                        'warming_rate': rate,
                        'band_level': band_level,
                        'color_index': band_level
                    })

        horizon_df = pd.DataFrame(horizon_data)
        return horizon_df, bands

    def create_static_horizon_chart(self, horizon_df, bands):
        """
        创建静态地平线图
        """
        print("创建静态地平线图...")

        fig = go.Figure()

        # 为每个行政区创建地平线
        for i, district in enumerate(self.districts):
            district_data = horizon_df[horizon_df['district'] == district].sort_values('year')

            if not district_data.empty:
                # 创建每个分层的区域
                for band_level in range(len(bands) - 1):
                    band_data = district_data[district_data['band_level'] == band_level]

                    if not band_data.empty:
                        # 计算该分层在y轴的位置和高度
                        y_base = i  # 基础位置
                        band_height = 0.8  # 每个分层的高度

                        # 创建矩形区域
                        for _, row in band_data.iterrows():
                            fig.add_trace(go.Scatter(
                                x=[row['year'] - 0.4, row['year'] + 0.4, row['year'] + 0.4, row['year'] - 0.4,
                                   row['year'] - 0.4],
                                y=[y_base, y_base, y_base + band_height, y_base + band_height, y_base],
                                fill='toself',
                                fillcolor=self.colors[band_level],
                                line=dict(width=0),
                                showlegend=False,
                                hoverinfo='text',
                                hovertext=(
                                    f"行政区: {district}<br>"
                                    f"年份: {row['year']}<br>"
                                    f"升温速率: {row['warming_rate']:.4f}°C/年<br>"
                                    f"颜色等级: {band_level + 1}"
                                ),
                                name=district
                            ))

        # 更新布局
        fig.update_layout(
            title={
                'text': '长沙市各行政区升温速率地平线图 (1974-2024)',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 24, 'color': '#2C3E50'}
            },
            height=600,
            showlegend=False,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial, sans-serif", color="#2C3E50"),
            xaxis=dict(
                title="年份",
                showgrid=True,
                gridcolor='lightgrey',
                tickmode='linear',
                dtick=5,
                range=[horizon_df['year'].min() - 1, horizon_df['year'].max() + 1]
            ),
            yaxis=dict(
                title="行政区",
                tickvals=list(range(len(self.districts))),
                ticktext=self.districts,
                showgrid=True,
                gridcolor='lightgrey',
                range=[-0.5, len(self.districts) - 0.5]
            )
        )

        # 添加颜色条说明
        fig.add_annotation(
            x=0.02, y=0.98,
            xref="paper", yref="paper",
            text="蓝色: 降温 | 红色: 升温",
            showarrow=False,
            bgcolor="white",
            bordercolor="black",
            borderwidth=1,
            font=dict(size=12)
        )

        return fig

    def create_animated_horizon_chart(self, horizon_df, bands):
        """
        创建动态地平线图
        """
        print("创建动态地平线图...")

        years = sorted(horizon_df['year'].unique())
        fig = go.Figure()

        # 初始帧
        initial_year = years[0] if years else 1974

        # 添加初始数据
        initial_data = horizon_df[horizon_df['year'] <= initial_year]
        for i, district in enumerate(self.districts):
            district_data = initial_data[initial_data['district'] == district]

            for _, row in district_data.iterrows():
                fig.add_trace(go.Scatter(
                    x=[row['year']],
                    y=[i + 0.4],
                    mode='markers',
                    marker=dict(
                        size=20,
                        color=self.colors[row['band_level']],
                        opacity=0.8
                    ),
                    name=district,
                    showlegend=False,
                    hoverinfo='skip'
                ))

        # 创建动画帧
        frames = []
        for current_year in years:
            frame_data = []
            data_up_to_year = horizon_df[horizon_df['year'] <= current_year]

            for i, district in enumerate(self.districts):
                district_data = data_up_to_year[data_up_to_year['district'] == district].sort_values('year')

                for _, row in district_data.iterrows():
                    frame_data.append(go.Scatter(
                        x=[row['year']],
                        y=[i + 0.4],
                        mode='markers',
                        marker=dict(
                            size=20,
                            color=self.colors[row['band_level']],
                            opacity=0.8,
                            line=dict(width=1, color='white')
                        ),
                        name=district,
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=(
                            f"行政区: {district}<br>"
                            f"年份: {row['year']}<br>"
                            f"升温速率: {row['warming_rate']:.4f}°C/年"
                        )
                    ))

            frames.append(go.Frame(
                data=frame_data,
                name=str(current_year),
                layout=go.Layout(
                    annotations=[
                        dict(
                            text=f"{current_year}",
                            x=0.5, y=1.02,
                            xref="paper", yref="paper",
                            showarrow=False,
                            font=dict(size=24, color="#2C3E50", family="Arial"),
                            bgcolor="white",
                            bordercolor="lightgray",
                            borderwidth=1
                        )
                    ]
                )
            ))

        fig.frames = frames

        # 添加动画控件
        sliders = [{
            'active': 0,
            'currentvalue': {
                'font': {'size': 16, 'color': '#2C3E50'},
                'prefix': '年份: ',
                'xanchor': 'center'
            },
            'transition': {'duration': 300, 'easing': 'cubic-in-out'},
            'x': 0.1, 'len': 0.9,
            'xanchor': 'left', 'y': 0,
            'yanchor': 'top',
            'pad': {'b': 10, 't': 50},
            'steps': [
                {
                    'args': [[str(year)], {
                        'frame': {'duration': 300, 'redraw': True},
                        'mode': 'immediate',
                        'transition': {'duration': 300}
                    }],
                    'label': str(year),
                    'method': 'animate'
                } for year in years
            ]
        }]

        play_button = [{
            'type': 'buttons',
            'showactive': False,
            'x': 0.1, 'y': 0,
            'xanchor': 'right', 'yanchor': 'top',
            'pad': {'t': 50, 'r': 10},
            'buttons': [{
                'args': [None, {
                    'frame': {'duration': 500, 'redraw': True},
                    'fromcurrent': True,
                    'transition': {'duration': 300, 'easing': 'quadratic-in-out'}
                }],
                'label': '▶️ 播放',
                'method': 'animate'
            }, {
                'args': [[None], {
                    'frame': {'duration': 0, 'redraw': True},
                    'mode': 'immediate',
                    'transition': {'duration': 0}
                }],
                'label': '⏸️ 暂停',
                'method': 'animate'
            }]
        }]

        # 更新布局
        fig.update_layout(
            title={
                'text': '长沙市各行政区升温速率动态地平线图',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 24, 'color': '#2C3E50', 'family': 'Arial'}
            },
            height=700,
            showlegend=False,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial, sans-serif", color="#2C3E50"),
            xaxis=dict(
                title="年份",
                showgrid=True,
                gridcolor='lightgrey',
                range=[horizon_df['year'].min() - 1, horizon_df['year'].max() + 1]
            ),
            yaxis=dict(
                title="行政区",
                tickvals=list(range(len(self.districts))),
                ticktext=self.districts,
                showgrid=True,
                gridcolor='lightgrey',
                range=[-0.5, len(self.districts) - 0.5]
            ),
            sliders=sliders,
            updatemenus=play_button
        )

        return fig


def main():
    """
    主函数
    """
    # CSV文件路径
    csv_file_path = r"D:\PythonDrawing\数据计算\年升温速率.csv"

    # 创建图表实例
    chart_maker = ChangshaHorizonChart(csv_file_path)

    # 从CSV文件读取数据
    df = chart_maker.load_data_from_csv()

    if not df.empty:
        print(f"\n数据统计:")
        print(f"总数据点: {len(df)}")
        print(f"年份范围: {df['year'].min()} 到 {df['year'].max()}")
        print(f"升温速率范围: {df['warming_rate'].min():.4f} 到 {df['warming_rate'].max():.4f} °C/年")

        # 准备地平线图数据
        horizon_df, bands = chart_maker.create_horizon_chart_data(df, num_bands=6)

        print(f"\n分层范围:")
        for i in range(len(bands) - 1):
            color_name = "蓝色" if i < 3 else "红色"
            print(f"  分层{i + 1} ({color_name}): {bands[i]:.4f} - {bands[i + 1]:.4f}")

        # 创建静态地平线图
        static_fig = chart_maker.create_static_horizon_chart(horizon_df, bands)
        static_fig.write_html("changsha_horizon_static.html")
        print("\n静态地平线图已保存: changsha_horizon_static.html")

        # 创建动态地平线图
        animated_fig = chart_maker.create_animated_horizon_chart(horizon_df, bands)
        animated_fig.write_html("changsha_horizon_animated.html")
        print("动态地平线图已保存: changsha_horizon_animated.html")

        print("\n所有地平线图生成完成！")

    else:
        print("未读取到有效数据，请检查CSV文件路径和格式。")


if __name__ == "__main__":
    main()