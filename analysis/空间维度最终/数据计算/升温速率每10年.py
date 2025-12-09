import pandas as pd
import numpy as np
from pyecharts.charts import Geo
from pyecharts import options as opts
from pyecharts.globals import ChartType


def calculate_decadal_warming_rate(df):
    """
    按每10年滑动窗口计算升温速率，取加权平均
    """
    df.columns = ['行政区', '年份', '年均温', '年平均最高气温', '年平均最低气温']
    annual_rates = {}

    for district in df['行政区'].unique():
        data = df[df['行政区'] == district].copy()
        data.sort_values('年份', inplace=True)

        decadal_slopes = []
        weights = []

        for start_year in range(1974, 2024 - 8):  # 每10年一个窗口
            end_year = start_year + 9
            window_data = data[(data['年份'] >= start_year) & (data['年份'] <= end_year)]
            if len(window_data) < 8:
                continue
            years = window_data['年份'].values.astype(float)
            temps = window_data['年均温'].values.astype(float)
            slope, _ = np.polyfit(years, temps, 1)
            duration = end_year - start_year + 1
            decadal_slopes.append(slope)
            weights.append(duration)

        avg_rate = np.average(decadal_slopes, weights=weights) if decadal_slopes else 0.0
        annual_rates[district] = round(avg_rate, 6)

    return annual_rates


def create_changsha_ripple_map(annual_rates, output_html="长沙升温速率_涟漪地图.html"):
    """
    创建高级风格的长沙市升温速率涟漪地图：
    - 白底 + 浅蓝轮廓
    - 地图不显示区名
    - 涟漪点带纯文字标签（无背景框）
    - 使用 OWID 风格配色
    """
    changsha_coords = {
        "芙蓉区": [113.035, 28.195],
        "天心区": [112.980, 28.050],
        "岳麓区": [112.786, 28.120],
        "开福区": [113.010, 28.340],
        "雨花区": [113.130, 28.035],
        "望城区": [112.800, 28.350],
        "长沙县": [113.200, 28.300],
        "宁乡市": [112.500, 28.250],
        "浏阳市": [113.700, 28.150]
    }

    data_pair = [
        (district, round(rate, 3))
        for district, rate in annual_rates.items()
        if district in changsha_coords
    ]

    min_rate = min(annual_rates.values())
    max_rate = max(annual_rates.values())

    # OWID 风格 · 细粒度分级（6级）
    visual_pieces = [
        {"min": 0.35, "label": "🔥 极强升温", "color": "#900020"},
        {"min": 0.30, "max": 0.35, "label": "🔴 强升温", "color": "#E04351"},
        {"min": 0.25, "max": 0.30, "label": "🟠 显著升温", "color": "#F5A623"},
        {"min": 0.20, "max": 0.25, "label": "🟡 中等升温", "color": "#D67B4F"},
        {"min": 0.15, "max": 0.20, "label": "🟢 轻微升温", "color": "#4B88A2"},
        {"max": 0.15, "label": "🔵 基本稳定", "color": "#7CA8C6"}
    ]

    # 创建图表
    geo = Geo(
        init_opts=opts.InitOpts(
            width="1200px",
            height="800px",
            bg_color="#FFFFFF"  # 纯白背景
        )
    )

    # 添加地图 schema —— 关键修改：隐藏区域名称
    try:
        geo.add_schema(
            maptype="长沙",
            itemstyle_opts=opts.ItemStyleOpts(
                border_color="#d9d9d9",       # 浅灰边框
                area_color="rgba(248, 245, 240, 0.7)",  # 浅天蓝色填充，柔和协调
                border_width=1.2
            ),
            label_opts=opts.LabelOpts(is_show=False)  # ✅ 关键：关闭地图上原有区名
        )
    except Exception as e:
        print("⚠️ 长沙地图未注册，使用湖南地图替代...")
        geo.add_schema(
            maptype="湖南",
            center=[113.0, 28.2],
            zoom=8,
            itemstyle_opts=opts.ItemStyleOpts(
                border_color="#e0e0e0",
                area_color="rgba(240, 245, 255, 0.6)",
                border_width=1.2
            ),
            label_opts=opts.LabelOpts(is_show=False)  # ✅ 不显示任何区名
        )

    # 注册自定义坐标
    for name, coord in changsha_coords.items():
        geo.add_coordinate(name, coord[0], coord[1])

    # 添加涟漪散点
    geo.add(
        series_name="升温速率",
        data_pair=data_pair,
        type_=ChartType.EFFECT_SCATTER,
        symbol_size=14,
        itemstyle_opts=opts.ItemStyleOpts(color="#E04351"),
        effect_opts=opts.EffectOpts(
            scale=4.5,
            brush_type="fill",
            period=3,
            color="#E04351"
        ),
        label_opts=opts.LabelOpts(
            is_show=True,
            formatter="{b}",         # 只显示区名
            color="#333333",        # 深灰文字
            font_size=10,
            font_weight="bold",
            background_color="none", # ✅ 移除背景框
            border_color="none",
            padding=0               # ✅ 完全去框
        )
    )

    # 设置全局选项
    geo.set_global_opts(
        title_opts=opts.TitleOpts(
            title="长沙市各行政区十年平均升温速率分布",
            subtitle="基于1974–2024年气温趋势分析 · 每10年拟合斜率后加权平均",
            pos_left="center",
            title_textstyle_opts=opts.TextStyleOpts(
                color="#1a1a1a",
                font_size=20,
                font_weight="bold",
                font_family="SimHei, Microsoft YaHei"
            ),
            subtitle_textstyle_opts=opts.TextStyleOpts(
                color="#666",
                font_size=12,
                font_family="Arial, sans-serif"
            )
        ),
        tooltip_opts=opts.TooltipOpts(
            trigger="item",
            formatter="""
            <div style='padding: 8px; background: rgba(255,255,255,0.9); 
                        border: 1px solid #ddd; border-radius: 5px;'>
                <div style='font-size: 16px; font-weight: bold; color: #333;'>{b}</div>
                <div style='font-size: 14px; color: #E04351; margin-top: 4px;'>
                    升温速率: <b>{c}°C/年</b>
                </div>
                <div style='font-size: 12px; color: #999; margin-top: 4px;'>1974–2024 年趋势</div>
            </div>
            """,
            axis_pointer_type="shadow"
        ),
        visualmap_opts=opts.VisualMapOpts(
            min_=min_rate,
            max_=max_rate,
            is_piecewise=True,
            pieces=visual_pieces,
            textstyle_opts=opts.TextStyleOpts(color="#333"),
            pos_left="left",
            pos_top="300px",
            orient="vertical",
        ),
        legend_opts=opts.LegendOpts(is_show=False)
    )

    # 渲染
    geo.render(output_html)
    print(f"✅ 地图已生成：{output_html}")
    return geo


# ================================
# ✅ 主程序入口
# ================================
def main():
    csv_path = r"D:\PythonDrawing\数据计算\行政区气温情况.csv"

    print("📊 正在加载并处理数据...")
    try:
        df = pd.read_csv(csv_path)
        rates = calculate_decadal_warming_rate(df)

        print("📈 各行政区十年平均升温速率：")
        for k, v in sorted(rates.items(), key=lambda x: x[1], reverse=True):
            print(f"   {k}: {v:.6f} °C/年")

        create_changsha_ripple_map(rates, "长沙升温速率_涟漪地图.html")

        print("\n🎉 成功生成可视化地图！")
        print("📌 打开以下文件查看结果：")
        print("   → 长沙升温速率_涟漪地图.html")

    except Exception as e:
        print(f"❌ 错误：{e}")


if __name__ == "__main__":
    main()
