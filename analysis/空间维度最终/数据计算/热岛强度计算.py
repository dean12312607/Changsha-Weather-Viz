import pandas as pd
import numpy as np
import os
import glob
import warnings

warnings.filterwarnings('ignore')


class ChangshaHeatIslandAnalysis:
    def __init__(self, data_folder_path):
        """
        初始化长沙热岛分析类
        """
        self.data_folder_path = data_folder_path
        # 定义城区和郊区
        self.urban_districts = ['芙蓉区', '岳麓区', '开福区', '雨花区']  # 城区
        self.rural_districts = ['望城区',  '宁乡市']  # 郊区

    def load_all_data(self):
        """
        读取所有行政区的温度数据
        """
        print("正在读取所有行政区的温度数据...")

        # 存储数据结构：{行政区: {年份: {月份: 温度数据}}}
        all_data = {}
        all_districts = self.urban_districts + self.rural_districts

        for district in all_districts:
            all_data[district] = {}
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

    def calculate_annual_temperatures(self, all_data):
        """
        计算每个行政区每年的平均温度
        """
        print("计算各行政区年度温度...")

        annual_temps_data = []
        all_districts = self.urban_districts + self.rural_districts

        for district in all_districts:
            if district not in all_data:
                continue

            district_data = all_data[district]

            for year, monthly_data in district_data.items():
                if not monthly_data:
                    continue

                # 收集各月平均气温数据
                monthly_avg_temps = []

                for month, stats in monthly_data.items():
                    if not pd.isna(stats['月平均气温']):
                        monthly_avg_temps.append(stats['月平均气温'])

                # 计算年度平均温度（需要有至少10个月的数据）
                if len(monthly_avg_temps) >= 10:
                    annual_avg_temp = np.mean(monthly_avg_temps)

                    # 判断区域类型
                    area_type = '城区' if district in self.urban_districts else '郊区'

                    annual_temps_data.append({
                        '行政区': district,
                        '区域类型': area_type,
                        '年份': year,
                        '年均温': round(annual_avg_temp, 2)
                    })

        df_annual_temps = pd.DataFrame(annual_temps_data)
        return df_annual_temps

    def calculate_heat_island_intensity(self, df_annual_temps):
        """
        计算热岛强度：城区平均温度 - 郊区平均温度
        """
        print("计算热岛强度...")

        heat_island_results = []

        # 获取所有年份
        years = sorted(df_annual_temps['年份'].unique())

        for year in years:
            year_data = df_annual_temps[df_annual_temps['年份'] == year]

            # 分别计算城区和郊区的平均温度
            urban_data = year_data[year_data['区域类型'] == '城区']
            rural_data = year_data[year_data['区域类型'] == '郊区']

            # 检查数据完整性
            if len(urban_data) < len(self.urban_districts) * 0.6:  # 至少60%的城区数据
                continue
            if len(rural_data) < len(self.rural_districts) * 0.6:  # 至少60%的郊区数据
                continue

            # 计算城区平均温度和郊区平均温度
            urban_avg_temp = urban_data['年均温'].mean()
            rural_avg_temp = rural_data['年均温'].mean()

            # 计算热岛强度
            heat_island_intensity = round(urban_avg_temp - rural_avg_temp, 2)

            # 识别最热的城区和最冷的郊区
            hottest_urban = urban_data.loc[urban_data['年均温'].idxmax()]
            coldest_rural = rural_data.loc[rural_data['年均温'].idxmin()]

            heat_island_results.append({
                '年份': year,
                '城区平均温度': round(urban_avg_temp, 2),
                '郊区平均温度': round(rural_avg_temp, 2),
                '热岛强度': heat_island_intensity,
                '最热城区': hottest_urban['行政区'],
                '最热城区温度': hottest_urban['年均温'],
                '最冷郊区': coldest_rural['行政区'],
                '最冷郊区温度': coldest_rural['年均温'],
                '城区数量': len(urban_data),
                '郊区数量': len(rural_data)
            })

        return pd.DataFrame(heat_island_results)

    def calculate_seasonal_heat_island(self, all_data):
        """
        计算季节性热岛强度
        """
        print("计算季节性热岛强度...")

        seasonal_results = []

        # 季节定义
        seasons = {
            '春季': [3, 4, 5],
            '夏季': [6, 7, 8],
            '秋季': [9, 10, 11],
            '冬季': [12, 1, 2]
        }

        all_districts = self.urban_districts + self.rural_districts

        for year in range(1974, 2025):
            # 检查该年份是否有足够数据
            has_enough_data = True
            for district in all_districts:
                if district not in all_data or year not in all_data[district]:
                    has_enough_data = False
                    break

            if not has_enough_data:
                continue

            for season_name, season_months in seasons.items():
                urban_temps = []
                rural_temps = []

                # 收集各区域该季节的温度数据
                for district in all_districts:
                    if district not in all_data or year not in all_data[district]:
                        continue

                    district_season_temps = []
                    for month in season_months:
                        if month in all_data[district][year]:
                            temp = all_data[district][year][month]['月平均气温']
                            if not pd.isna(temp):
                                district_season_temps.append(temp)

                    if district_season_temps:
                        season_avg = np.mean(district_season_temps)
                        if district in self.urban_districts:
                            urban_temps.append(season_avg)
                        else:
                            rural_temps.append(season_avg)

                # 计算季节性热岛强度
                if urban_temps and rural_temps:
                    urban_season_avg = np.mean(urban_temps)
                    rural_season_avg = np.mean(rural_temps)
                    season_heat_island = round(urban_season_avg - rural_season_avg, 2)

                    seasonal_results.append({
                        '年份': year,
                        '季节': season_name,
                        '城区平均温度': round(urban_season_avg, 2),
                        '郊区平均温度': round(rural_season_avg, 2),
                        '热岛强度': season_heat_island
                    })

        return pd.DataFrame(seasonal_results)

    def analyze_heat_island_trends(self, heat_island_df):
        """
        分析热岛强度趋势
        """
        print("分析热岛强度趋势...")

        if len(heat_island_df) < 5:
            print("数据不足，无法进行趋势分析")
            return pd.DataFrame()

        # 计算热岛强度的线性趋势
        years = heat_island_df['年份'].values
        intensities = heat_island_df['热岛强度'].values

        from scipy import stats
        slope, intercept, r_value, p_value, std_err = stats.linregress(years, intensities)

        # 计算每10年的变化趋势
        trend_per_decade = round(slope * 10, 3)

        trend_analysis = {
            '起始年份': years[0],
            '结束年份': years[-1],
            '分析年数': len(years),
            '平均热岛强度': round(np.mean(intensities), 3),
            '最大热岛强度': round(np.max(intensities), 3),
            '最小热岛强度': round(np.min(intensities), 3),
            '趋势斜率': round(slope, 4),
            '每10年变化': trend_per_decade,
            '决定系数R²': round(r_value ** 2, 3),
            'p值': round(p_value, 4),
            '趋势显著性': '显著' if p_value < 0.05 else '不显著'
        }

        return pd.DataFrame([trend_analysis])

    def save_results(self, heat_island_df, seasonal_df, trend_df):
        """
        保存所有结果
        """
        print("保存分析结果...")

        try:
            # 保存年度热岛强度
            heat_island_df.to_csv('年度热岛强度.csv', index=False, encoding='utf-8-sig')
            print("✓ 年度热岛强度.csv 已保存")

            # 保存季节性热岛强度
            seasonal_df.to_csv('季节性热岛强度.csv', index=False, encoding='utf-8-sig')
            print("✓ 季节性热岛强度.csv 已保存")

            # 保存趋势分析
            trend_df.to_csv('热岛强度趋势分析.csv', index=False, encoding='utf-8-sig')
            print("✓ 热岛强度趋势分析.csv 已保存")

        except Exception as e:
            print(f"保存文件时出错: {e}")

    def print_summary(self, heat_island_df, seasonal_df, trend_df):
        """
        打印分析摘要
        """
        print("\n" + "=" * 60)
        print("热岛强度分析摘要")
        print("=" * 60)

        print(f"\n1. 数据概况:")
        print(f"   分析年份: {heat_island_df['年份'].min()} - {heat_island_df['年份'].max()}")
        print(f"   总年数: {len(heat_island_df)}")
        print(f"   城区: {', '.join(self.urban_districts)}")
        print(f"   郊区: {', '.join(self.rural_districts)}")

        print(f"\n2. 热岛强度统计:")
        avg_intensity = heat_island_df['热岛强度'].mean()
        max_intensity = heat_island_df['热岛强度'].max()
        min_intensity = heat_island_df['热岛强度'].min()
        print(f"   平均热岛强度: {avg_intensity:.2f}°C")
        print(f"   最大热岛强度: {max_intensity:.2f}°C")
        print(f"   最小热岛强度: {min_intensity:.2f}°C")

        if not trend_df.empty:
            print(f"\n3. 趋势分析:")
            trend = trend_df.iloc[0]
            print(f"   每10年变化: {trend['每10年变化']}°C")
            print(f"   趋势显著性: {trend['趋势显著性']} (p值: {trend['p值']})")

        print(f"\n4. 季节性特征:")
        seasonal_avg = seasonal_df.groupby('季节')['热岛强度'].mean()
        for season, intensity in seasonal_avg.items():
            print(f"   {season}: {intensity:.2f}°C")


def main():
    """
    主函数
    """
    # 数据路径
    data_folder = r"D:\PythonDrawing\spider\weather_data\changsha_temperature_data_1974_2024"

    # 创建分析实例
    analyzer = ChangshaHeatIslandAnalysis(data_folder)

    # 1. 读取所有数据
    all_data = analyzer.load_all_data()

    # 2. 计算年度温度
    df_annual_temps = analyzer.calculate_annual_temperatures(all_data)

    # 3. 计算热岛强度
    heat_island_df = analyzer.calculate_heat_island_intensity(df_annual_temps)

    # 4. 计算季节性热岛强度
    seasonal_df = analyzer.calculate_seasonal_heat_island(all_data)

    # 5. 分析趋势
    trend_df = analyzer.analyze_heat_island_trends(heat_island_df)

    # 6. 保存结果
    analyzer.save_results(heat_island_df, seasonal_df, trend_df)

    # 7. 打印摘要
    analyzer.print_summary(heat_island_df, seasonal_df, trend_df)

    print("\n热岛强度分析完成！")


if __name__ == "__main__":
    main()