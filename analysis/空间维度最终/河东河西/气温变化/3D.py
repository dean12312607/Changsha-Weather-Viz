import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.patches as mpatches
import os

# === 1. 设置路径与输出目录 ===
data_path = r"D:\PythonDrawing\数据计算\河东河西气温.csv"
output_dir = r"D:\PythonDrawing\output"
os.makedirs(output_dir, exist_ok=True)

# === 2. 读取并处理数据（自动编码）===
def read_csv_with_encoding(path):
    encodings = ['utf-8', 'gbk', 'cp936']
    for encoding in encodings:
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"无法解码文件，请检查格式：{path}")

df = read_csv_with_encoding(data_path)
df.columns = df.columns.str.strip()

# 必需字段检查
required_cols = ['年份', '地区', '年均温']
if not all(col in df.columns for col in required_cols):
    raise ValueError(f"❌ 缺少必要列：{required_cols}")

# 数据清洗
df['年份'] = df['年份'].astype(int)
df['地区'] = df['地区'].str.replace('河东地区', '河东').str.replace('河西地区', '河西')

# 提取河东和河西
hedong = df[df['地区'] == '河东'].copy()
hexi = df[df['地区'] == '河西'].copy()

# 合并年份
years = sorted(set(hedong['年份']) & set(hexi['年份']))
hedong = hedong[hedong['年份'].isin(years)].sort_values('年份')
hexi = hexi[hexi['年份'].isin(years)].sort_values('年份')

# 获取温度值
temp_hedong = hedong['年均温'].values
temp_hexi = hexi['年均温'].values

# 归一化颜色（越暖越红）
norm = plt.Normalize(vmin=min(temp_hedong.min(), temp_hexi.min()),
                    vmax=max(temp_hedong.max(), temp_hexi.max()))
cmap = plt.get_cmap("RdYlBu_r")

# === 3. 创建 3D 图形 ===
fig = plt.figure(figsize=(14, 9), dpi=150)
ax = fig.add_subplot(111, projection='3d')

# 配置
xpos = [1] * len(years)      # 河东 x=1
ypos = [2] * len(years)       # 河西 x=2
zpos = np.zeros(len(years))   # 底部从 z=0 开始

dx = dy = 0.4 * np.ones_like(zpos)  # 柱子宽度
dz_hedong = temp_hedong - temp_hedong.min() + 0.5  # 抬升防止过短
dz_hexi = temp_hexi - temp_hexi.min() + 0.5

# 绘制柱子
bars1 = ax.bar3d(xpos, ypos, zpos,
                 dx, dy, dz_hedong,
                 color=[cmap(norm(t)) for t in temp_hedong],
                 alpha=0.9, shade=True, label='河东')

bars2 = ax.bar3d(ypos, xpos, zpos,
                 dy, dx, dz_hexi,
                 color=[cmap(norm(t)) for t in temp_hexi],
                 alpha=0.9, shade=True, label='河西')

# 设置标签
ax.set_xticks([1, 2])
ax.set_xticklabels(['河东', '河西'], fontsize=14)
ax.set_yticks([])
ax.set_zlabel('年均温 (°C)', fontsize=12)

# 年份作为 y 轴辅助提示
plt.figtext(0.05, 0.02, f"时间跨度：{years[0]}–{years[-1]}（共{len(years)}年）", fontsize=10, color='gray')

# 标题
ax.set_title('长沙河东与河西地区气温演化对比\n3D立体柱状图（可拖动旋转）',
            fontsize=16, fontweight='bold', pad=20)

# 图例（自定义）
color_bar = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
color_bar.set_array([])
cbar = plt.colorbar(color_bar, shrink=0.6, aspect=20, pad=0.08)
cbar.set_label('年均温高低', rotation=270, labelpad=15)

# 灯光效果优化
ax.view_init(elev=20, azim=30)  # 初始视角
ax.dist = 10                   # 视距

# 添加年份文字标注（在背面）
for i, year in enumerate(years):
    ax.text(1.2, 2.2, min(dz_hedong[i], dz_hexi[i]) + 0.3,
           str(year), ha='center', va='bottom', fontsize=8, color='black', alpha=0.7)

# === 4. 保存与显示 ===
plt.tight_layout()
save_path = os.path.join(output_dir, "长沙3D气温对比图.png")
plt.savefig(save_path, dpi=300, facecolor='white', edgecolor='none', bbox_inches='tight')
plt.show()

print(f"✅ 3D 柱状图已成功生成！")
print(f"📄 图片已保存至：{save_path}")
print("\n🟢 使用方法：")
print("  - 弹出窗口中：鼠标拖动 → 旋转视图")
print("  - 滚轮 → 缩放")
print("  - 可最大化查看细节")
