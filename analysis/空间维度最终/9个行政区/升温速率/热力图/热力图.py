import pandas as pd
import numpy as np
import os
import glob
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings

# 忽略警告信息
warnings.filterwarnings('ignore')


def calculate_monthly_seasonal_warming_rates(data_folder_path, output_excel_path):
    """
    计算长沙市各个区各月份和季节的升温速率并保存到Excel

    参数:
    data_folder_path: 温度数据文件夹路径
    output_excel_path: 输出Excel文件路径
    """

    # 长沙市的行政区列表
    districts = ['芙蓉区', '天心区', '岳麓区', '开福区', '雨花区', '望城区', '长沙县', '宁乡市', '浏阳市']

    # 存储所有区的月度数据，使用字典嵌套结构：{行政区: {月份: {年份列表, 温度列表}}}
    all_monthly_data = {district: {month: {'years': [], 'temps': []} for month in range(1, 13)} for district in
                        districts}

    # 设置中文字体，确保图表能正常显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
    plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

    # 季节定义：春季(3-5月)、夏季(6-8月)、秋季(9-11月)、冬季(12-2月)
    seasons = {
        '春季': [3, 4, 5],
        '夏季': [6, 7, 8],
        '秋季': [9, 10, 11],
        '冬季': [12, 1, 2]
    }

    # 遍历每个行政区，读取对应的温度数据文件
    for district in districts:
        # 打印当前处理的行政区信息
        print(f"正在处理 {district} 的数据...")

        # 构建文件路径模式，匹配该行政区的所有温度数据文件
        pattern = os.path.join(data_folder_path, f"{district}_*_温度数据*.xlsx")
        # 使用glob查找所有匹配的文件
        files = glob.glob(pattern)

        # 检查是否找到文件，如果没有找到则跳过该行政区
        if not files:
            print(f"警告: 未找到 {district} 的数据文件")
            continue

        # 遍历该行政区的每个数据文件
        for file in files:
            try:
                # 从文件名中提取年份信息
                filename = os.path.basename(file)
                # 分割文件名并提取年份部分，移除"年"字
                year_str = filename.split('_')[1].replace('年', '')
                # 将年份字符串转换为整数
                year = int(year_str)

                # 读取Excel文件的"月度统计"工作表
                df = pd.read_excel(file, sheet_name='月度统计')

                # 检查数据框是否为空，如果为空则跳过该文件
                if df.empty:
                    print(f"警告: 文件 {file} 的月度统计数据为空")
                    continue

                # 查找月平均气温列，遍历所有列名寻找包含"月平均气温"的列
                temp_column = None
                for col in df.columns:
                    if '月平均气温' in col:
                        temp_column = col
                        break

                # 如果未找到月平均气温列，则跳过该文件
                if temp_column is None:
                    print(f"警告: 在文件 {file} 中未找到月平均气温列")
                    continue

                # 遍历数据框的每一行，提取各月份的温度数据
                for _, row in df.iterrows():
                    # 获取月份信息并转换为整数
                    month = int(row['月份'])
                    # 获取该月的平均气温
                    monthly_temp = row[temp_column]

                    # 将年份和温度数据存储到对应的数据结构中
                    all_monthly_data[district][month]['years'].append(year)
                    all_monthly_data[district][month]['temps'].append(monthly_temp)

                # 打印读取成功的年份信息
                print(f"  已读取 {year} 年数据")

            except Exception as e:
                # 如果读取文件过程中出现错误，打印错误信息并继续处理其他文件
                print(f"读取文件 {file} 时出错: {str(e)}")
                continue

    # 初始化存储升温速率的数据结构
    # 月度升温速率：{月份: {行政区: 速率数据}}
    monthly_rates = {month: {} for month in range(1, 13)}
    # 季节升温速率：{季节: {行政区: 速率数据}}
    seasonal_rates = {season: {} for season in seasons.keys()}
    # 年度升温速率：{行政区: 速率}
    annual_rates = {}

    # 计算每个行政区的升温速率
    for district in districts:
        # 计算各月份升温速率
        for month in range(1, 13):
            # 获取该行政区该月份的数据
            data = all_monthly_data[district][month]
            # 检查数据点数量是否足够（至少5个）
            if len(data['years']) >= 5:
                years = data['years']
                temps = data['temps']

                # 按年份排序数据，确保时间序列正确
                sorted_data = sorted(zip(years, temps))
                years_sorted = [item[0] for item in sorted_data]
                temps_sorted = [item[1] for item in sorted_data]

                # 使用线性回归计算升温趋势
                slope, intercept, r_value, p_value, std_err = stats.linregress(years_sorted, temps_sorted)

                # 存储计算结果，转换为每10年的升温速率
                monthly_rates[month][district] = {
                    'rate_per_decade': slope * 10,  # 转换为10年尺度
                    'r_squared': r_value ** 2,  # 决定系数
                    'p_value': p_value,  # p值
                    'data_points': len(years_sorted)  # 数据点数量
                }

        # 计算各季节升温速率
        for season, months in seasons.items():
            seasonal_years = []
            seasonal_temps = []

            # 收集该季节所有月份的数据
            for month in months:
                data = all_monthly_data[district][month]
                seasonal_years.extend(data['years'])
                seasonal_temps.extend(data['temps'])

            # 检查数据点数量是否足够（至少10个）
            if len(seasonal_years) >= 10:
                # 按年份排序数据
                sorted_data = sorted(zip(seasonal_years, seasonal_temps))
                years_sorted = [item[0] for item in sorted_data]
                temps_sorted = [item[1] for item in sorted_data]

                # 使用线性回归计算季节升温趋势
                slope, intercept, r_value, p_value, std_err = stats.linregress(years_sorted, temps_sorted)

                # 存储季节升温速率结果
                seasonal_rates[season][district] = {
                    'rate_per_decade': slope * 10,
                    'r_squared': r_value ** 2,
                    'p_value': p_value,
                    'data_points': len(years_sorted)
                }

    # 返回计算得到的升温速率数据
    return monthly_rates, seasonal_rates, annual_rates


def create_seasonal_heatmap_static(seasonal_rates, districts):
    """
    创建静态的季节升温速率热力图

    参数:
    seasonal_rates: 季节升温速率数据
    districts: 行政区列表

    返回:
    seasonal_df: 季节升温速率数据框
    """
    # 定义季节显示顺序
    seasons_order = ['春季', '夏季', '秋季', '冬季']

    # 准备热力图数据矩阵
    seasonal_matrix = []
    # 遍历每个行政区
    for district in districts:
        row = []
        # 遍历每个季节
        for season in seasons_order:
            # 检查该行政区在该季节是否有数据
            if district in seasonal_rates[season]:
                # 获取升温速率数据
                row.append(seasonal_rates[season][district]['rate_per_decade'])
            else:
                # 没有数据的位置用NaN填充
                row.append(np.nan)
        # 将该行政区的数据添加到矩阵中
        seasonal_matrix.append(row)

    # 创建数据框，行索引为行政区，列索引为季节
    seasonal_df = pd.DataFrame(seasonal_matrix, index=districts, columns=seasons_order)

    # 创建大尺寸画布，确保图表显示清晰
    plt.figure(figsize=(14, 10))

    # 使用seaborn绘制热力图
    sns.heatmap(seasonal_df,  # 数据框
                annot=True,  # 在格子中显示数值
                fmt='.2f',  # 数值格式，保留2位小数
                cmap='RdBu_r',  # 颜色映射，红蓝渐变色
                center=0,  # 颜色中心点为0
                cbar_kws={'label': '升温速率 (°C/10年)', 'shrink': 0.8})  # 颜色条设置

    # 设置图表标题和坐标轴标签
    plt.title('长沙市各行政区季节升温速率热力图', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('季节', fontsize=12)
    plt.ylabel('行政区', fontsize=12)

    # 调整布局，确保所有元素都能正确显示
    plt.tight_layout()
    # 保存图表为PNG文件，高分辨率
    plt.savefig('季节升温速率热力图_静态.png', dpi=300, bbox_inches='tight')
    # 显示图表
    plt.show()

    # 返回数据框供后续使用
    return seasonal_df


def create_seasonal_heatmap_interactive(seasonal_rates, districts):
    """
    创建交互式的季节升温速率热力图

    参数:
    seasonal_rates: 季节升温速率数据
    districts: 行政区列表

    返回:
    fig: 交互式图表对象
    """
    # 定义季节显示顺序
    seasons_order = ['春季', '夏季', '秋季', '冬季']

    # 准备数据列表，用于创建数据框
    data = []
    # 遍历每个行政区和每个季节
    for district in districts:
        for season in seasons_order:
            # 检查该行政区在该季节是否有数据
            if district in seasonal_rates[season]:
                # 获取升温速率
                rate = seasonal_rates[season][district]['rate_per_decade']
                # 添加到数据列表
                data.append({
                    '行政区': district,
                    '季节': season,
                    '升温速率 (°C/10年)': rate
                })

    # 创建数据框
    df = pd.DataFrame(data)

    # 创建数据透视表，将数据转换为热力图所需的矩阵格式
    pivot_df = df.pivot(index='行政区', columns='季节', values='升温速率 (°C/10年)')
    # 确保列顺序正确
    pivot_df = pivot_df.reindex(columns=seasons_order)

    # 创建交互式热力图
    fig = px.imshow(pivot_df.values,  # 数据矩阵
                    x=seasons_order,  # x轴标签（季节）
                    y=districts,  # y轴标签（行政区）
                    color_continuous_scale='RdBu_r',  # 颜色映射
                    aspect="auto")  # 自动调整宽高比

    # 更新图表布局
    fig.update_layout(
        title='长沙市各行政区季节升温速率热力图',  # 图表标题
        xaxis_title='季节',  # x轴标题
        yaxis_title='行政区',  # y轴标题
        coloraxis_colorbar=dict(title='升温速率<br>(°C/10年)')  # 颜色条标题
    )

    # 添加数值标注到每个格子
    for i, district in enumerate(districts):
        for j, season in enumerate(seasons_order):
            # 检查该位置是否有数据
            if district in seasonal_rates[season]:
                # 获取升温速率
                rate = seasonal_rates[season][district]['rate_per_decade']
                # 根据季节决定文字颜色：春季和夏季用白色，秋季和冬季用黑色
                if season in ['春季', '夏季']:
                    text_color = 'white'  # 春季和夏季使用白色文字
                else:
                    text_color = 'black'  # 秋季和冬季使用黑色文字
                # 添加文字标注
                fig.add_annotation(
                    x=j, y=i,  # 标注位置
                    text=f'{rate:.2f}',  # 标注文本，保留2位小数
                    showarrow=False,  # 不显示箭头
                    font=dict(color=text_color)  # 设置文字颜色
                )

    # 显示交互式图表
    fig.show()
    # 保存为HTML文件，便于网页查看
    fig.write_html("季节升温速率热力图_交互式.html")

    # 返回图表对象
    return fig


def create_monthly_heatmap_static(monthly_rates, districts):
    """
    创建静态的月度升温速率热力图

    参数:
    monthly_rates: 月度升温速率数据
    districts: 行政区列表

    返回:
    monthly_df: 月度升温速率数据框
    """
    # 准备热力图数据矩阵
    monthly_matrix = []
    # 遍历每个行政区
    for district in districts:
        row = []
        # 遍历每个月份（1-12月）
        for month in range(1, 13):
            # 检查该行政区在该月份是否有数据
            if district in monthly_rates[month]:
                # 获取升温速率数据
                row.append(monthly_rates[month][district]['rate_per_decade'])
            else:
                # 没有数据的位置用NaN填充
                row.append(np.nan)
        # 将该行政区的数据添加到矩阵中
        monthly_matrix.append(row)

    # 创建数据框，行索引为行政区，列索引为月份
    monthly_df = pd.DataFrame(monthly_matrix,
                              index=districts,
                              columns=[f'{i}月' for i in range(1, 13)])

    # 创建大尺寸画布
    plt.figure(figsize=(16, 10))

    # 使用seaborn绘制热力图
    sns.heatmap(monthly_df,  # 数据框
                annot=True,  # 显示数值
                fmt='.2f',  # 数值格式
                cmap='RdBu_r',  # 颜色映射
                center=0,  # 颜色中心点
                cbar_kws={'label': '升温速率 (°C/10年)', 'shrink': 0.8})  # 颜色条设置

    # 设置图表标题和坐标轴标签
    plt.title('长沙市各行政区月度升温速率热力图', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('月份', fontsize=12)
    plt.ylabel('行政区', fontsize=12)

    # 调整布局
    plt.tight_layout()
    # 保存图表
    plt.savefig('月度升温速率热力图_静态.png', dpi=300, bbox_inches='tight')
    # 显示图表
    plt.show()

    # 返回数据框
    return monthly_df


def create_monthly_heatmap_interactive(monthly_rates, districts):
    """
    创建交互式的月度升温速率热力图

    参数:
    monthly_rates: 月度升温速率数据
    districts: 行政区列表

    返回:
    fig: 交互式图表对象
    """
    # 准备数据列表
    data = []
    # 遍历每个行政区和每个月份
    for district in districts:
        for month in range(1, 13):
            # 检查该行政区在该月份是否有数据
            if district in monthly_rates[month]:
                # 获取升温速率
                rate = monthly_rates[month][district]['rate_per_decade']
                # 添加到数据列表
                data.append({
                    '行政区': district,
                    '月份': f'{month}月',
                    '升温速率 (°C/10年)': rate
                })

    # 创建数据框
    df = pd.DataFrame(data)

    # 创建数据透视表
    pivot_df = df.pivot(index='行政区', columns='月份', values='升温速率 (°C/10年)')

    # 确保月份顺序正确（1月到12月）
    month_columns = [f'{i}月' for i in range(1, 13)]
    pivot_df = pivot_df.reindex(columns=month_columns)

    # 创建交互式热力图
    fig = px.imshow(pivot_df.values,  # 数据矩阵
                    x=month_columns,  # x轴标签（月份）
                    y=districts,  # y轴标签（行政区）
                    color_continuous_scale='RdBu_r',  # 颜色映射
                    aspect="auto")  # 自动调整宽高比

    # 更新图表布局
    fig.update_layout(
        title='长沙市各行政区月度升温速率热力图（交互式）',
        xaxis_title='月份',
        yaxis_title='行政区',
        coloraxis_colorbar=dict(title='升温速率<br>(°C/10年)')
    )

    # 添加数值标注
    for i, district in enumerate(districts):
        for j, month in enumerate(month_columns):
            # 从月份字符串中提取月份数字
            month_num = int(month.replace('月', ''))
            # 检查该位置是否有数据
            if district in monthly_rates[month_num]:
                # 获取升温速率
                rate = monthly_rates[month_num][district]['rate_per_decade']
                # 根据月份决定文字颜色：春季(3-5月)和夏季(6-8月)用白色，其他月份用黑色
                if month_num in [3, 12]:  # 春季和夏季月份
                    text_color = 'white'  # 春季和夏季使用白色文字
                else:
                    text_color = 'black'  # 秋季和冬季使用黑色文字
                # 添加文字标注
                fig.add_annotation(
                    x=j, y=i,  # 标注位置
                    text=f'{rate:.2f}',  # 标注文本
                    showarrow=False,  # 不显示箭头
                    font=dict(color=text_color)  # 设置文字颜色
                )

    # 显示图表
    fig.show()
    # 保存为HTML文件
    fig.write_html("月度升温速率热力图_交互式.html")

    # 返回图表对象
    return fig






def main():
    """
    主函数：执行完整的分析流程
    """
    # 数据文件夹路径
    data_folder = r"D:\PythonDrawing\spider\weather_data\changsha_temperature_data_1974_2024"
    output_file = "长沙市各行政区月度季节升温速率分析结果.xlsx"

    print("开始分析长沙市各行政区月度及季节升温速率...")
    print("=" * 80)

    # 计算升温速率数据
    monthly_rates, seasonal_rates, annual_rates = calculate_monthly_seasonal_warming_rates(data_folder, output_file)

    # 长沙市的行政区列表
    districts = ['芙蓉区', '天心区', '岳麓区', '开福区', '雨花区', '望城区', '长沙县', '宁乡市', '浏阳市']

    print("\n开始生成可视化图表...")

    # 1. 季节升温速率热力图
    print("生成季节升温速率热力图...")
    seasonal_df = create_seasonal_heatmap_static(seasonal_rates, districts)
    seasonal_fig_interactive = create_seasonal_heatmap_interactive(seasonal_rates, districts)

    # 2. 月度升温速率热力图
    print("生成月度升温速率热力图...")
    monthly_df = create_monthly_heatmap_static(monthly_rates, districts)
    monthly_fig_interactive = create_monthly_heatmap_interactive(monthly_rates, districts)




    print("\n所有图表生成完成！")
    print("静态图已保存为PNG文件")
    print("交互式图已保存为HTML文件")


# 程序入口点
if __name__ == "__main__":
    # 执行主函数
    main()