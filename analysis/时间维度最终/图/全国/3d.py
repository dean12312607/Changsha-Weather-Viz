import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import urllib.request
import numpy as np

# ==============================================================================
# 🛠️ 【配置区域】 修改这里来改变地图风格和内容
# ==============================================================================

# 1. 你的数据文件路径
FILE_PATH = r"C:\Users\wyt15\Desktop\数据可视化期末大作业\DATA\中国气温数据_完整版_1974_2024.xlsx"

# 2. 你想要对比的城市 (确保 Excel 里有这些城市)
#    格式： "城市名": "所属省份的行政代码"
#    说明：直辖市 (北京/上海/重庆/天津) 不需要代码，写 None 即可。
#    查询代码：湖北=420000, 江西=360000, 广东=440000, 浙江=330000... (完整列表可百度 "中国行政区划代码")
TARGET_CITIES_CONFIG = {
    "长沙": "430000",  # 湖南省
    "重庆": None,  # 直辖市
    "福州": "350000",  # 福建省
    "武汉": "420000", # 如果你想加武汉，取消这行注释
    # "北京": None,     # 如果你想加北京，取消这行注释
}

# 3. 城市标签坐标 (用于手动微调文字位置，防止重叠)
#    如果不填，代码会自动尝试计算中心点，但手动填最准。
CITY_LABEL_COORDS = {
    "长沙市": [28.2282, 112.9388],
    "重庆市": [30.0000, 107.5000],
    "福州市": [26.0745, 119.2965],
    "武汉市": [30.5928, 114.3055],
    "北京市": [40.1000, 116.4000],
}

# 4. 🎨 颜色配置 (修改这里改变风格)
STYLE_CONFIG = {
    # 背景省份 (无数据)
    "bg_color": "#EEEEEE",  # 浅灰色背景
    "bg_border_color": "#999999",  # 深灰色省界线
    "bg_text_color": "#AAAAAA",  # 省份名字颜色 (淡灰，不抢眼)

    # 目标城市 (有数据)
    "city_border_color": "#000000",  # 黑色描边 (强调)
    "city_border_width": 2,  # 描边粗细
    "city_text_color": "#000000",  # 城市名字颜色 (黑色，显眼)

    # 数据热力图颜色 (越深越热)
    "color_scale": "Reds",  # 可选: "Reds", "OrRd", "YlOrRd", "Viridis"
    "temp_range": [35, 42],  # 温度区间：35度开始变色，42度最深
}

# ==============================================================================
# 🚀 代码逻辑区 (一般不需要修改)
# ==============================================================================

print("Step 1/5: 读取并处理数据...")

try:
    try:
        df = pd.read_excel(FILE_PATH)
    except:
        df = pd.read_csv(FILE_PATH)
except FileNotFoundError:
    print(f"❌ 错误：找不到文件，请检查 FILE_PATH 设置。\n路径: {FILE_PATH}")
    exit()

# 提取配置中的城市列表
target_city_names = list(TARGET_CITIES_CONFIG.keys())
df = df[df['城市'].isin(target_city_names)].copy()
df['City_Full'] = df['城市'].apply(lambda x: x + "市" if "市" not in x else x)

# 计算年度最高温
df['最高温度'] = pd.to_numeric(df['最高温度'], errors='coerce')
df_agg = df.groupby(['年份', 'City_Full'])['最高温度'].max().reset_index()

# 补全时间轴
years = range(df_agg['年份'].min(), df_agg['年份'].max() + 1)
cities = df_agg['City_Full'].unique()
full_index = pd.MultiIndex.from_product([years, cities], names=['年份', 'City_Full'])
df_full = pd.DataFrame(index=full_index).reset_index()
df_final = pd.merge(df_full, df_agg, on=['年份', 'City_Full'], how='left')
df_final.sort_values(by=['年份', 'City_Full'], inplace=True)

# ==========================================
# 地图数据自动组装
# ==========================================
print("Step 2/5: 智能获取地图轮廓...")


def download_json(url):
    try:
        with urllib.request.urlopen(url) as response:
            return json.load(response)
    except:
        return None


# 1. 下载全国背景
china_map_url = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"
china_provinces = download_json(china_map_url)

if not china_provinces:
    print("❌ 无法连接到地图服务器，请检查网络。")
    exit()

# 2. 提取省份标签坐标 (用于背景显示名字)
province_labels = []
for feature in china_provinces['features']:
    props = feature['properties']
    if 'center' in props and props['center']:
        province_labels.append({
            "name": props['name'],
            "lon": props['center'][0],
            "lat": props['center'][1]
        })
    elif 'centroid' in props and props['centroid']:  # 备用字段
        province_labels.append({
            "name": props['name'],
            "lon": props['centroid'][0],
            "lat": props['centroid'][1]
        })

# 3. 组装目标城市轮廓
target_features = []
print(f"   正在查找 {len(TARGET_CITIES_CONFIG)} 个城市的轮廓...")

for city_name, province_code in TARGET_CITIES_CONFIG.items():
    found = False

    # Case A: 直辖市 (直接在全国地图里)
    if province_code is None:
        for feature in china_provinces['features']:
            if city_name in feature['properties']['name']:
                target_features.append(feature)
                found = True
                break

    # Case B: 普通城市 (去省份地图里挖)
    else:
        prov_url = f"https://geo.datav.aliyun.com/areas_v3/bound/{province_code}_full.json"
        prov_map = download_json(prov_url)
        if prov_map:
            for feature in prov_map['features']:
                if city_name in feature['properties']['name']:
                    target_features.append(feature)
                    found = True
                    break

    if not found:
        print(f"   ⚠️ 警告：未找到城市 [{city_name}] 的轮廓，请检查省份代码是否正确。")

custom_cities_geojson = {
    "type": "FeatureCollection",
    "features": target_features
}

# ==========================================
# 绘图
# ==========================================
print("Step 3/5: 渲染地图...")

fig = px.choropleth_mapbox(
    df_final,
    geojson=custom_cities_geojson,
    locations='City_Full',
    featureidkey="properties.name",
    color='最高温度',
    animation_frame='年份',
    color_continuous_scale=STYLE_CONFIG["color_scale"],
    range_color=STYLE_CONFIG["temp_range"],
    zoom=5,
    center={"lat": 30.0, "lon": 110.0},  # 自动居中一点
    opacity=1.0,
    hover_name='City_Full',
    hover_data={'年份': False, 'City_Full': False, '最高温度': True}
)

# ==========================================
# 添加标签层 (背景省份 + 目标城市)
# ==========================================
print("Step 4/5: 添加文字标签...")

# 1. 背景省份标签 (浅色)
prov_df = pd.DataFrame(province_labels)
fig.add_trace(go.Scattermapbox(
    lat=prov_df['lat'],
    lon=prov_df['lon'],
    mode='text',
    text=prov_df['name'],
    textfont=dict(size=10, color=STYLE_CONFIG["bg_text_color"]),  # 小字体，浅色
    hoverinfo='skip',
    showlegend=False
))

# 2. 目标城市标签 (深色，强调)
target_label_data = []
for city_full in cities:
    # 优先使用配置的坐标，如果没有则跳过或默认
    if city_full in CITY_LABEL_COORDS:
        coords = CITY_LABEL_COORDS[city_full]
        target_label_data.append({'City': city_full, 'Lat': coords[0], 'Lon': coords[1]})

if target_label_data:
    target_labels_df = pd.DataFrame(target_label_data)
    fig.add_trace(go.Scattermapbox(
        lat=target_labels_df['Lat'],
        lon=target_labels_df['Lon'],
        mode='text',
        text=target_labels_df['City'],
        textfont=dict(size=14, color=STYLE_CONFIG["city_text_color"], family="Arial Black"),
        hoverinfo='skip',
        showlegend=False
    ))

# ==========================================
# 样式应用
# ==========================================
print("Step 5/5: 应用 OWID 风格配置...")

fig.update_layout(
    mapbox_style="white-bg",
    mapbox_layers=[
        # 背景层
        {
            "sourcetype": "geojson",
            "source": china_provinces,
            "type": "fill",
            "color": STYLE_CONFIG["bg_color"],
            "below": "traces"
        },
        # 背景边框
        {
            "sourcetype": "geojson",
            "source": china_provinces,
            "type": "line",
            "color": STYLE_CONFIG["bg_border_color"],
            "line": {"width": 1},
            "below": "traces"
        }
    ],
    title_text="<b>城市年度极端高温对比 (1974-2024)</b>",
    margin={"r": 0, "t": 40, "l": 0, "b": 0},
    coloraxis_colorbar=dict(
        title="最高温(°C)",
        tickvals=[35, 38, 40, 42],
        bgcolor="rgba(255,255,255,0)",
        x=0.02, y=0.25  # 图例位置
    ),
    updatemenus=[{
        "buttons": [
            {
                "args": [None, {"frame": {"duration": 600, "redraw": True}, "fromcurrent": True}],
                "label": "▶ 播放",
                "method": "animate"
            },
            {
                "args": [[None], {"frame": {"duration": 0, "redraw": True}, "mode": "immediate",
                                  "transition": {"duration": 0}}],
                "label": "⏸ 暂停",
                "method": "animate"
            }
        ],
        "type": "buttons",
        "showactive": False,
        "x": 0.1,
        "y": 0.1
    }]
)

# 目标城市边框加粗
fig.update_traces(
    selector=dict(type='choroplethmapbox'),
    marker_line_width=STYLE_CONFIG["city_border_width"],
    marker_line_color=STYLE_CONFIG["city_border_color"]
)

output_file = "Final_Configurable_Map.html"
fig.write_html(output_file)
print(f"\n✅ 成功！文件已生成: {output_file}")
print(
    "🔍 提示：\n1. 背景省份现在有浅灰色名字了。\n2. 目标城市有黑色加粗名字。\n3. 修改代码开头的 CONFIG 字典可以随意换颜色和加城市。")