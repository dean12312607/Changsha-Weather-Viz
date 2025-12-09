# 导入所需库（基础数据处理+可视化）
import pandas as pd  # 用于数据读取和透视表处理
import numpy as np   # 用于数值计算（如数组操作、边界生成）
import matplotlib.pyplot as plt  # 核心绘图库
from matplotlib.colors import ListedColormap  # 用于创建自定义离散颜色映射
import os  # 用于文件路径处理（确保输出文件夹存在）

# ===================== 1. 全局绘图样式配置（修复边框颜色错误） =====================
# 解决中文显示乱码问题（指定3种常用中文字体，优先级从高到低）
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
# 解决负号显示异常（避免负号变成方块）
plt.rcParams['axes.unicode_minus'] = False
# 控制默认图像分辨率（150 DPI，临时预览用；最终保存用300 DPI高清）
plt.rcParams['figure.dpi'] = 150
# 隐藏上边框、右边框（减少视觉干扰）
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False
# 隐藏左边框（无纵轴），保留下边框（承载横轴刻度）
plt.rcParams['axes.spines.left'] = False
plt.rcParams['axes.spines.bottom'] = True  # 仅控制“是否显示”下边框，布尔值
# 单独配置边框颜色：通过rcParams直接设置所有边框的默认颜色（正确方式）
plt.rcParams['axes.edgecolor'] = '#cccccc'  # 下边框颜色设为浅灰色，避免刺眼

# ===================== 2. 自定义颜色配置（核心视觉参数） =====================
# 严格使用用户指定的6种颜色，按“强降温→微降温→微升温→强升温”顺序排列
colors = [
    '#2166ac',  # 深蓝：对应“强降温”（最负的升温速率）
    '#67a9cf',  # 中蓝：对应“弱降温”（次负的升温速率）
    '#d1e5f0',  # 浅蓝：对应“微降温”（接近0的负升温速率）
    '#fddbc7',  # 浅红：对应“微升温”（接近0的正升温速率）
    '#ef8a62',  # 中红：对应“弱升温”（次正的升温速率）
    '#b2182b'  # 深红：对应“强升温”（最正的升温速率）
]
# 创建离散颜色映射（ListedColormap）：每个颜色对应独立区间，无过渡色
custom_cmap = ListedColormap(colors)

# ===================== 3. 数据读取与预处理（确保绘图数据合规） =====================
# 数据文件路径（需根据实际文件位置修改，r前缀表示“原始字符串”，避免转义符问题）
file_path = r"D:\PythonDrawing\数据计算\年升温速率.csv"
# 读取CSV数据到DataFrame（表格格式）
df = pd.read_csv(file_path)

# 处理年份列：确保为整数类型（避免因年份是字符串导致排序/索引错误）
df['年份'] = pd.to_numeric(df['年份'], errors='coerce').astype(int)

# 数据筛选：1. 保留1979-2024年的数据；2. 删除关键列缺失的行
df = df[(df['年份'] >= 1979) & (df['年份'] <= 2024)].dropna(subset=['行政区', '年份', '升温速率'])

# 构建透视表：将“长格式”数据转为“宽格式”（适配地平线图的矩阵结构）
pivot_df = df.pivot(index='行政区', columns='年份', values='升温速率')

# 数据补全与排序：确保时间序列连续、行政区顺序一致
districts = sorted(df['行政区'].unique())
years = np.arange(1979, 2025)
pivot_df = pivot_df.reindex(columns=years).reindex(districts)

# 提取关键维度参数（用于后续绘图范围控制）
n_districts = len(districts)  # 行政区数量（如9个，控制y轴行数）
n_years = len(years)          # 年份数量（如46年，控制x轴长度）

# ===================== 4. 颜色分层边界计算（确保颜色与数据匹配） =====================
# 计算升温速率的“最大绝对值”：确保颜色映射对称（负向降温与正向升温的颜色范围一致）
max_abs = max(abs(pivot_df.min().min()), abs(pivot_df.max().max()))

# 生成颜色分层边界：将[-max_abs, max_abs]均匀分为7个边界（对应6种颜色的6个区间）
bounds = np.linspace(-max_abs, max_abs, len(colors) + 1)

# ===================== 5. 核心绘图参数（控制地平线图的尺寸和显示效果） =====================
row_height = 1.0  # 每个行政区的“行高”（y轴方向的高度）
data_scale = 10   # 数据放大系数：将升温速率的数值放大，让颜色块的高度更明显
base_y = np.arange(n_districts) * row_height  # 每个行政区的“基准y坐标”（确定每行起始位置）

# ===================== 6. 创建画布与绘制地平线图（核心绘图逻辑） =====================
# 创建画布对象：fig是整个画布，ax是绘图区域（子图）
fig, ax = plt.subplots(figsize=(16, 9))

# 循环绘制每个行政区的分层面积图（i：行政区索引，从0到n_districts-1）
for i in range(n_districts):
    # 获取当前行政区的“年度升温速率数据”（1维数组，长度=年份数量）
    district_data = pivot_df.iloc[i].values
    # 获取当前行政区的“基准y坐标”（确定该行在y轴的位置）
    current_base = base_y[i]

    # 循环绘制当前行政区的“每个颜色层”（j：颜色索引，从0到5，对应6种颜色）
    # 从深色到浅色绘制：确保深色（强升/降温）在下层，浅色（微升/降温）在上层，避免遮挡
    for j in range(len(colors)):
        # 获取当前颜色层对应的“速率范围边界”（lower=下限，upper=上限）
        lower = bounds[j]
        upper = bounds[j + 1]
        # 裁剪数据：只保留当前颜色层范围内的速率值（超出范围的部分被截断）
        layer_data = np.clip(district_data, lower, upper)
        # 计算当前颜色层的“填充高度”：相对于该层下限的高度（确保高度为正值）
        fill_height = layer_data - lower
        # 过滤负高度：将小于0的高度设为0（避免出现向下填充的异常）
        fill_height = np.where(fill_height < 0, 0, fill_height)

        # 绘制“连续波动的面积图”（地平线图的核心元素）
        ax.fill_between(
            x=np.arange(n_years),  # x轴数据：年份索引（0到45，对应1979到2024）
            y1=current_base,       # 填充的“下边界”：当前行政区的基准y坐标（行的底部）
            y2=current_base + fill_height * data_scale,  # 填充的“上边界”：基准+放大后的高度
            color=colors[j],       # 填充颜色：当前循环的颜色（严格匹配用户指定）
            alpha=0.95,            # 透明度：0.95表示轻微透明（避免完全不透明导致层间遮挡）
            edgecolor='white',     # 颜色层的“边缘线颜色”：白色（区分不同颜色层，增强层次感）
            linewidth=0.4          # 边缘线宽度：0.4像素（细线条，避免边缘线过粗遮挡细节）
        )

# ===================== 7. 坐标轴与图表样式美化（提升可读性和美观度） =====================
# -------------------- 横轴（年份轴）配置（保留小刻度，优化样式） --------------------
# 1. 设置“主刻度”（每5年一个，带标签）
major_ticks = np.arange(0, n_years, 5)
ax.set_xticks(major_ticks)
ax.set_xticklabels(years[::5], fontsize=9, fontweight='normal')  # 字体不加粗，字号9（适中）

# 2. 设置“小刻度”（每年一个，仅刻度线无标签，匹配参照图）
minor_ticks = np.arange(0, n_years, 1)
ax.set_xticks(minor_ticks, minor=True)

# 3. 优化刻度线样式
ax.tick_params(
    axis='x',
    which='major',  # 主刻度（带标签的）
    length=6,       # 刻度线长度（稍长，突出主刻度）
    color='#999999',# 刻度线颜色（浅灰，不刺眼）
    pad=1           # 标签与刻度线的距离（避免拥挤）
)
ax.tick_params(
    axis='x',
    which='minor',  # 小刻度（仅线无标签）
    length=3,       # 刻度线长度（短于主刻度，区分层级）
    color='#cccccc' ,# 刻度线颜色（更浅，弱化次要信息）
    pad=1
)

# 4. 隐藏横轴标签（按参照图风格）
ax.set_xlabel('')

# -------------------- 纵轴处理（去掉传统纵轴，行政区名称左移） --------------------
# 1. 隐藏传统纵轴的刻度和标签
ax.set_yticks([])
ax.set_ylabel('')

# 2. 将行政区名称直接绘制在每行左侧（替代纵轴，字体不加粗）
for i in range(n_districts):
    ax.text(
        x=-1,  # 位置：X轴左侧（超出主图1个单位，避免拥挤）
        y=base_y[i] + row_height/2,  # 垂直居中：行高的1/2处
        s=districts[i],
        ha='right',  # 水平右对齐（文字靠向主图）
        va='center', # 垂直居中
        fontsize=9,  # 字号9（与横轴标签一致，协调）
        fontweight='normal'  # 字体不加粗（按要求）
    )

# -------------------- 行分隔线（增强行与行的区分） --------------------
for y in base_y:
    ax.axhline(
        y=y,              # 分隔线位置：每行的底部边界
        color='#f0f0f0',  # 颜色：极浅灰（几乎透明，仅作微弱区分）
        linestyle='-',    # 线型：实线
        linewidth=0.6,    # 线宽：0.6像素（细，不干扰颜色层）
        alpha=0.7         # 透明度：0.7（弱化，避免抢焦点）
    )

# -------------------- 图表标题（仅标题加粗，其余不加粗） --------------------
ax.set_title(
    '长沙市各行政区年升温速率（1979–2024）\n分层波动地平线图',  # 主标题+副标题（换行用\n）
    fontsize=12,               # 标题字号14（比其他文字大，突出主题）
    fontweight='bold',         # 仅标题加粗（按要求）
    color='#333333',           # 颜色：深灰（比纯黑柔和）
    pad=10                     # 标题与图表的距离（18像素，避免太近）
)

# -------------------- 颜色条（字体不加粗，优化样式） --------------------
cbar = plt.colorbar(
    mappable=plt.cm.ScalarMappable(cmap=custom_cmap, norm=plt.Normalize(-max_abs, max_abs)),
    ax=ax,             # 颜色条关联的绘图区域
    shrink=0.92,       # 颜色条长度：图表宽度的92%（适配布局）
    aspect=30,         # 宽高比30:1（细长型，符合常规颜色条比例）
    pad=0.01           # 与主图的距离（2%，避免拥挤）
)
# 颜色条标签（不加粗）
cbar.set_label(
    '升温速率 (°C/年)',
    fontsize=8,
    fontweight='normal',  # 字体不加粗
    color='#666666'       # 颜色：中灰（不抢焦点）
)
# 颜色条刻度标签（不加粗）
cbar.set_ticks(bounds)
cbar.set_ticklabels(
    [f'{x:.2f}' for x in bounds],
    fontsize=8,
    fontweight='normal'
)
# 优化颜色条边框（单独设置，避免继承全局边框颜色）
cbar.outline.set_color('#eeeeee')
cbar.outline.set_linewidth(0.8)

# ===================== 8. 图表保存与显示（确保结果可复用） =====================
# 定义图片输出路径（需根据实际保存位置修改）
output_path = r"D:\PythonDrawing\结果输出\长沙升温速率地平线图_清晰版.png"
# 确保输出文件夹存在：若“结果输出”文件夹不存在，则创建（避免保存时报错）
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# 保存图片（高清格式，适合报告/论文使用）
plt.savefig(
    output_path,            # 保存路径
    dpi=300,                # 图片分辨率：300 DPI（高清，满足印刷/专业报告要求）
    bbox_inches='tight',    # 紧凑布局：自动裁剪图片边缘的空白（避免空白太多）
    facecolor='white'       # 图片背景色：白色（适合插入文档，避免透明背景的适配问题）
)

# 打印保存成功的提示（告知用户图片位置）
print(f"图表已保存至：{output_path}")

# 在屏幕上显示图表（交互式查看，关闭窗口后程序结束）
plt.show()