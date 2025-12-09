from pyecharts import options as opts
from pyecharts.charts import Bar

# 准备数据 - 从长沙市热岛强度数据_长格式.xlsx获取
time_periods = ["1971-2010", "1971-1990", "1991-2010"]  # 时间段

# 平均气温贡献率数据
avg_temp_contribution = [27.6, -157.7, 46.2]  # 平均气温贡献率

# 平均最高气温贡献率数据
avg_max_temp_contribution = [31.5, 157.4, 28.2]  # 平均最高气温贡献率

# 平均最低气温贡献率数据
avg_min_temp_contribution = [31.4, -9.0, 55.7]  # 平均最低气温贡献率

# 创建堆叠柱状图实例
stacked_bar_chart = (
    Bar()
    .add_xaxis(xaxis_data=time_periods)  # 添加x轴数据（时间段）
    .add_yaxis(
        series_name="平均气温",  # 数据系列1名称
        y_axis=avg_temp_contribution,  # 平均气温贡献率数据
        stack="stack1",  # 堆叠分组
        label_opts=opts.LabelOpts(is_show=True),  # 显示数据标签
        itemstyle_opts=opts.ItemStyleOpts(color="#c23531"),  # 设置柱状图颜色
    )
    .add_yaxis(
        series_name="平均最高气温",  # 数据系列2名称
        y_axis=avg_max_temp_contribution,  # 平均最高气温贡献率数据
        stack="stack1",  # 堆叠分组
        label_opts=opts.LabelOpts(is_show=True),  # 显示数据标签
        itemstyle_opts=opts.ItemStyleOpts(color="#2f4554"),  # 设置柱状图颜色
    )
    .add_yaxis(
        series_name="平均最低气温",  # 数据系列3名称
        y_axis=avg_min_temp_contribution,  # 平均最低气温贡献率数据
        stack="stack1",  # 堆叠分组
        label_opts=opts.LabelOpts(is_show=True),  # 显示数据标签
        itemstyle_opts=opts.ItemStyleOpts(color="#61a0a8"),  # 设置柱状图颜色
    )
    .set_global_opts(
        title_opts=opts.TitleOpts(
            title="长沙市热岛效应对气温变化的贡献率",  # 图表标题
            subtitle="单位：%",  # 图表副标题
        ),
        tooltip_opts=opts.TooltipOpts(
            trigger="axis",  # 触发类型为坐标轴
            axis_pointer_type="shadow"  # 阴影指示器
        ),
        xaxis_opts=opts.AxisOpts(
            name="时间段",  # x轴名称
            type_="category",  # 类别型坐标轴
        ),
        yaxis_opts=opts.AxisOpts(
            name="贡献率（%）",  # y轴名称
            type_="value",  # 数值型坐标轴
        ),
        legend_opts=opts.LegendOpts(pos_left="right"),  # 图例位置
    )
)

# 渲染图表到HTML文件
stacked_bar_chart.render("heat_island_contribution_rate.html")
print("热岛贡献率堆叠条形图已生成：heat_island_contribution_rate.html")