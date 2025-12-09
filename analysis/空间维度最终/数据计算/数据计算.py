import pandas as pd
import numpy as np
import os
import glob
from scipy import stats
import warnings

warnings.filterwarnings('ignore')


class ChangshaTemperatureAnalysis:
    def __init__(self, data_folder_path):
        """
        初始化长沙温度分析类
        """
        self.data_folder_path = data_folder_path
        self.districts = ['芙蓉区', '天心区', '岳麓区', '开福区', '雨花区', '望城区', '长沙县', '宁乡市', '浏阳市']

        # 定义河东河西地区划分
        self.east_districts = ['芙蓉区', '天心区', '开福区', '雨花区', '长沙县']  # 河东地区
        self.west_districts = ['岳麓区', '望城区', '宁乡市', '浏阳市']  # 河西地区

    def load_all_data(self):
        """
        读取所有行政区的温度数据
        """
        print("正在读取所有行政区的温度数据...")

        # 存储数据结构：{行政区: {年份: {月份: 温度数据}}}
        all_data = {district: {} for district in self.districts}

        for district in self.districts:
            print(f"处理 {district} 数据...")

            # 匹配文件
            pattern = os.path.join(self.data_folder_path, f"{district}_*_温度数据*.xlsx")
            files = glob.glob(pattern)

            if not files:
                print(f"警告: 未找到 {district} 的数据文件")
                continue

            for file in files:
                try:
                    # 提取年份
                    filename = os.path.basename(file)
                    year_str = filename.split('_')[1].replace('年', '')
                    year = int(year_str)

                    # 读取月度统计数据
                    df_monthly = pd.read_excel(file, sheet_name='月度统计')

                    if df_monthly.empty:
                        continue

                    # 初始化该年份的数据结构
                    if year not in all_data[district]:
                        all_data[district][year] = {}

                    # 处理每月数据
                    for _, row in df_monthly.iterrows():
                        month = int(row['月份'])

                        # 存储月度统计信息
                        monthly_stats = {
                            '月平均最高温': row.get('月平均最高温', np.nan),
                            '月平均最低温': row.get('月平均最低温', np.nan),
                            '月平均气温': row.get('月平均气温', np.nan),
                            '月最高温': row.get('月最高温', np.nan),
                            '月最低温': row.get('月最低温', np.nan)
                        }

                        all_data[district][year][month] = monthly_stats

                    print(f"  已读取 {district} {year}年数据")

                except Exception as e:
                    print(f"读取文件 {file} 时出错: {str(e)}")
                    continue

        return all_data

    def calculate_district_annual_temperatures(self, all_data):
        """
        计算每个行政区的年均温、年平均最高气温、年平均最低气温
        """
        print("计算各行政区年度温度统计...")

        annual_temps_data = []

        for district in self.districts:
            district_data = all_data[district]

            for year, monthly_data in district_data.items():
                if not monthly_data:
                    continue

                # 收集各月数据
                monthly_avg_temps = []
                monthly_avg_max_temps = []
                monthly_avg_min_temps = []

                for month, stats in monthly_data.items():
                    if not pd.isna(stats['月平均气温']):
                        monthly_avg_temps.append(stats['月平均气温'])
                    if not pd.isna(stats['月平均最高温']):
                        monthly_avg_max_temps.append(stats['月平均最高温'])
                    if not pd.isna(stats['月平均最低温']):
                        monthly_avg_min_temps.append(stats['月平均最低温'])

                # 计算年度平均值（需要有至少10个月的数据）
                if len(monthly_avg_temps) >= 10:
                    annual_avg_temp = np.mean(monthly_avg_temps)
                    annual_avg_max_temp = np.mean(monthly_avg_max_temps) if monthly_avg_max_temps else np.nan
                    annual_avg_min_temp = np.mean(monthly_avg_min_temps) if monthly_avg_min_temps else np.nan

                    annual_temps_data.append({
                        '行政区': district,
                        '年份': year,
                        '年均温': round(annual_avg_temp, 2),
                        '年平均最高气温': round(annual_avg_max_temp, 2) if not pd.isna(annual_avg_max_temp) else np.nan,
                        '年平均最低气温': round(annual_avg_min_temp, 2) if not pd.isna(annual_avg_min_temp) else np.nan
                    })

        df_annual_temps = pd.DataFrame(annual_temps_data)
        return df_annual_temps

    def calculate_warming_rates(self, df_annual_temps):
        """
        计算每个行政区每年的升温速率（基于年均温的线性趋势）
        """
        print("计算各行政区升温速率...")

        warming_rates_data = []

        for district in self.districts:
            district_data = df_annual_temps[df_annual_temps['行政区'] == district].sort_values('年份')

            if len(district_data) < 5:  # 至少需要5年数据计算趋势
                continue

            years = district_data['年份'].values
            temps = district_data['年均温'].values

            # 使用滑动窗口方法计算每年的升温速率
            window_size = 5  # 5年窗口

            for i in range(window_size, len(years)):
                window_years = years[i - window_size:i + 1]  # 包含当前年的5年窗口
                window_temps = temps[i - window_size:i + 1]

                # 线性回归计算升温趋势
                slope, intercept, r_value, p_value, std_err = stats.linregress(window_years, window_temps)

                # 升温速率（°C/年）
                warming_rate = slope

                warming_rates_data.append({
                    '行政区': district,
                    '年份': years[i],
                    '升温速率': round(warming_rate, 4)
                })

        df_warming_rates = pd.DataFrame(warming_rates_data)
        return df_warming_rates

    def calculate_region_annual_temperatures(self, df_annual_temps):
        """
        计算河东河西地区的年度温度统计
        """
        print("计算河东河西地区温度统计...")

        region_temps_data = []

        # 计算河东地区
        east_data = df_annual_temps[df_annual_temps['行政区'].isin(self.east_districts)]
        east_annual = east_data.groupby('年份').agg({
            '年均温': 'mean',
            '年平均最高气温': 'mean',
            '年平均最低气温': 'mean'
        }).reset_index()

        for _, row in east_annual.iterrows():
            region_temps_data.append({
                '地区': '河东地区',
                '年份': row['年份'],
                '年均温': round(row['年均温'], 2),
                '年平均最高气温': round(row['年平均最高气温'], 2),
                '年平均最低气温': round(row['年平均最低气温'], 2)
            })

        # 计算河西地区
        west_data = df_annual_temps[df_annual_temps['行政区'].isin(self.west_districts)]
        west_annual = west_data.groupby('年份').agg({
            '年均温': 'mean',
            '年平均最高气温': 'mean',
            '年平均最低气温': 'mean'
        }).reset_index()

        for _, row in west_annual.iterrows():
            region_temps_data.append({
                '地区': '河西地区',
                '年份': row['年份'],
                '年均温': round(row['年均温'], 2),
                '年平均最高气温': round(row['年平均最高气温'], 2),
                '年平均最低气温': round(row['年平均最低气温'], 2)
            })

        df_region_temps = pd.DataFrame(region_temps_data)
        return df_region_temps

    def calculate_region_warming_rates(self, df_region_temps):
        """
        计算河东河西地区的升温速率
        """
        print("计算河东河西地区升温速率...")

        region_warming_data = []

        regions = ['河东地区', '河西地区']

        for region in regions:
            region_data = df_region_temps[df_region_temps['地区'] == region].sort_values('年份')

            if len(region_data) < 5:
                continue

            years = region_data['年份'].values
            temps = region_data['年均温'].values

            # 使用滑动窗口方法
            window_size = 5

            for i in range(window_size, len(years)):
                window_years = years[i - window_size:i + 1]
                window_temps = temps[i - window_size:i + 1]

                slope, intercept, r_value, p_value, std_err = stats.linregress(window_years, window_temps)

                region_warming_data.append({
                    '地区': region,
                    '年份': years[i],
                    '升温速率': round(slope, 4)
                })

        df_region_warming = pd.DataFrame(region_warming_data)
        return df_region_warming

    def save_all_tables(self, df_warming_rates, df_annual_temps, df_region_temps, df_region_warming):
        """
        保存所有表格为CSV文件
        """
        print("保存所有表格...")

        try:
            # 保存年升温速率表格
            df_warming_rates.to_csv('年升温速率.csv', index=False, encoding='utf-8-sig')
            print("✓ 年升温速率.csv 已保存")

            # 保存行政区气温情况表格
            df_annual_temps.to_csv('行政区气温情况.csv', index=False, encoding='utf-8-sig')
            print("✓ 行政区气温情况.csv 已保存")

            # 保存河东河西气温表格
            df_region_temps.to_csv('河东河西气温.csv', index=False, encoding='utf-8-sig')
            print("✓ 河东河西气温.csv 已保存")

            # 保存河东河西升温速率表格
            df_region_warming.to_csv('河东河西升温速率.csv', index=False, encoding='utf-8-sig')
            print("✓ 河东河西升温速率.csv 已保存")

        except Exception as e:
            print(f"保存文件时出错: {e}")

    def print_summary_statistics(self, df_warming_rates, df_annual_temps, df_region_temps, df_region_warming):
        """
        打印统计摘要
        """
        print("\n" + "=" * 50)
        print("数据统计摘要")
        print("=" * 50)

        print(f"\n1. 年升温速率统计:")
        print(f"   数据覆盖年份: {df_warming_rates['年份'].min()} - {df_warming_rates['年份'].max()}")
        print(
            f"   升温速率范围: {df_warming_rates['升温速率'].min():.4f} - {df_warming_rates['升温速率'].max():.4f} °C/年")
        print(f"   平均升温速率: {df_warming_rates['升温速率'].mean():.4f} °C/年")

        print(f"\n2. 行政区气温统计:")
        print(f"   年均温范围: {df_annual_temps['年均温'].min():.1f} - {df_annual_temps['年均温'].max():.1f} °C")

        print(f"\n3. 河东河西地区对比:")
        east_avg = df_region_temps[df_region_temps['地区'] == '河东地区']['年均温'].mean()
        west_avg = df_region_temps[df_region_temps['地区'] == '河西地区']['年均温'].mean()
        print(f"   河东地区平均温度: {east_avg:.1f} °C")
        print(f"   河西地区平均温度: {west_avg:.1f} °C")
        print(f"   温度差异: {abs(east_avg - west_avg):.1f} °C")


def main():
    """
    主函数
    """
    # 数据路径
    data_folder = r"D:\PythonDrawing\spider\weather_data\changsha_temperature_data_1974_2024"

    # 创建分析实例
    analyzer = ChangshaTemperatureAnalysis(data_folder)

    # 1. 读取所有数据
    all_data = analyzer.load_all_data()

    # 2. 计算行政区年度温度统计
    df_annual_temps = analyzer.calculate_district_annual_temperatures(all_data)

    # 3. 计算行政区升温速率
    df_warming_rates = analyzer.calculate_warming_rates(df_annual_temps)

    # 4. 计算河东河西地区温度统计
    df_region_temps = analyzer.calculate_region_annual_temperatures(df_annual_temps)

    # 5. 计算河东河西地区升温速率
    df_region_warming = analyzer.calculate_region_warming_rates(df_region_temps)

    # 6. 保存所有表格
    analyzer.save_all_tables(df_warming_rates, df_annual_temps, df_region_temps, df_region_warming)

    # 7. 打印统计摘要
    analyzer.print_summary_statistics(df_warming_rates, df_annual_temps, df_region_temps, df_region_warming)

    print("\n所有计算完成！")


if __name__ == "__main__":
    main()