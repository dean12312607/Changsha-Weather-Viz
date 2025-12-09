import os
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ==========================
# 1. 设置路径
# ==========================
base_dir = r"C:\Users\赵小小\.spyder-py3"
excel_file = os.path.join(base_dir, "长沙市1974年-2024年极端天气日数统计.xlsx")
output_html = os.path.join(base_dir, "长沙极端天气分析_交互式.html")

# 检查文件是否存在
if not os.path.exists(excel_file):
    raise FileNotFoundError
        
# ==========================
# 2. 读取 Excel（跳过前两行）
# ==========================
print("正在读取 Excel 文件...")
df_raw = pd.read_excel(excel_file, sheet_name=0, skiprows=2)  # 跳过第1行标题 + 第2行列名

# 手动设置列名（根据实际列顺序）
df_raw.columns = [
    "年份", 
    "极端高温日数（≥35℃）", 
    "极端低温日数（≤0℃）", 
    "总极端气温日数",
    "年极端最高温（℃）",
    "年极端最低温（℃）",
    "最高温集中月份",
    "最低温集中月份"
]

# 提取所需列并转换为数值
df = pd.DataFrame()
df["年份"] = df_raw["年份"].astype(str).str.replace("年", "").astype(int)
df["极端高温日数"] = pd.to_numeric(df_raw["极端高温日数（≥35℃）"], errors='coerce')
df["极端低温日数"] = pd.to_numeric(df_raw["极端低温日数（≤0℃）"], errors='coerce')
df["极端最高温"] = pd.to_numeric(df_raw["年极端最高温（℃）"], errors='coerce')
df["极端最低温"] = pd.to_numeric(df_raw["年极端最低温（℃）"], errors='coerce')

# 删除空行
df = df.dropna().reset_index(drop=True)

# 验证数据是否成功加载
if len(df) == 0:
    raise ValueError

print(f"✅ 成功加载 {len(df)} 年数据，年份范围: {df['年份'].min()} – {df['年份'].max()}")

# ==========================
# 3. 定义特殊年份
# ==========================
special_years_hot = [1981, 2008, 2013, 2024]
special_years_cold = [1977, 1983, 2008, 2018, 2024]

df["高亮_高温"] = df["年份"].isin(special_years_hot)
df["高亮_低温"] = df["年份"].isin(special_years_cold)

# ==========================
# 4. 计算线性回归趋势线
# ==========================
coef_high = np.polyfit(df["年份"], df["极端高温日数"], 1)
trend_high = np.polyval(coef_high, df["年份"])

coef_low = np.polyfit(df["年份"], df["极端低温日数"], 1)
trend_low = np.polyval(coef_low, df["年份"])

# ==========================
# 5. 创建交互式图表
# ==========================
fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=(
        "极端高温日数 vs 年份<br><sub>颜色表示极端最高温</sub>",
        "极端低温日数 vs 年份<br><sub>颜色表示极端最低温</sub>"
    ),
    horizontal_spacing=0.1
)

# --- 左图：高温 ---
normal_hot = df[~df["高亮_高温"]]
highlight_hot = df[df["高亮_高温"]]

# 普通点
fig.add_trace(go.Scatter(
    x=normal_hot["年份"],
    y=normal_hot["极端高温日数"],
    mode='markers',
    marker=dict(color=normal_hot["极端最高温"], colorscale='Reds', size=7,
                line=dict(width=0.5, color='black')),
    text=[f"年份: {y}<br>高温日数: {h} 天<br>最高温: {t}℃"
          for y, h, t in zip(normal_hot["年份"], normal_hot["极端高温日数"], normal_hot["极端最高温"])],
    hovertemplate='%{text}<extra></extra>',
    showlegend=False
), row=1, col=1)

# 高亮点
fig.add_trace(go.Scatter(
    x=highlight_hot["年份"],
    y=highlight_hot["极端高温日数"],
    mode='markers+text',
    marker=dict(color=highlight_hot["极端最高温"], colorscale='Reds', size=16,
                line=dict(width=2, color='gold')),
    text=highlight_hot["年份"].astype(str),
    textposition="top center",
    textfont=dict(color="darkred", size=10, weight="bold"),
    hovertemplate='%{text}<br>高温日数: %{y} 天<br>最高温: %{marker.color}℃<extra></extra>',
    showlegend=False
), row=1, col=1)

# 趋势线
fig.add_trace(go.Scatter(
    x=df["年份"], y=trend_high,
    mode='lines',
    line=dict(color='red', dash='dash', width=2),
    showlegend=False,
    hoverinfo='skip'
), row=1, col=1)

# --- 右图：低温 ---
normal_cold = df[~df["高亮_低温"]]
highlight_cold = df[df["高亮_低温"]]

# 普通点
fig.add_trace(go.Scatter(
    x=normal_cold["年份"],
    y=normal_cold["极端低温日数"],
    mode='markers',
    marker=dict(color=np.abs(normal_cold["极端最低温"]), colorscale='Blues_r', size=7,
                line=dict(width=0.5, color='black')),
    text=[f"年份: {y}<br>低温日数: {l} 天<br>最低温: {t}℃"
          for y, l, t in zip(normal_cold["年份"], normal_cold["极端低温日数"], normal_cold["极端最低温"])],
    hovertemplate='%{text}<extra></extra>',
    showlegend=False
), row=1, col=2)

# 高亮点
fig.add_trace(go.Scatter(
    x=highlight_cold["年份"],
    y=highlight_cold["极端低温日数"],
    mode='markers+text',
    marker=dict(color=np.abs(highlight_cold["极端最低温"]), colorscale='Blues_r', size=16,
                line=dict(width=2, color='orange')),
    text=highlight_cold["年份"].astype(str),
    textposition="top center",
    textfont=dict(color="darkblue", size=10, weight="bold"),
    customdata=highlight_cold["极端最低温"],
    hovertemplate='%{text}<br>低温日数: %{y} 天<br>最低温: %{customdata}℃<extra></extra>',
    showlegend=False
), row=1, col=2)

# 趋势线
fig.add_trace(go.Scatter(
    x=df["年份"], y=trend_low,
    mode='lines',
    line=dict(color='blue', dash='dash', width=2),
    showlegend=False,
    hoverinfo='skip'
), row=1, col=2)

# ==========================
# 6. 布局与保存
# ==========================
fig.update_layout(
    title="长沙市极端天气日数与气温关系分析 (1974–2024)",
    title_x=0.5,
    height=550,
    template="plotly_white",
    hovermode="closest"
)

fig.update_xaxes(title="年份", dtick=5)
fig.update_yaxes(title="极端高温日数（天）", row=1, col=1)
fig.update_yaxes(title="极端低温日数（天）", row=1, col=2)

fig.write_html(
    output_html,
    include_plotlyjs='inline',   # ✅ 把 JS 嵌入到 HTML 中
    full_html=True,
    config={'displayModeBar': True}
)

print(f"\n✅ 交互式图表已成功保存至:\n{output_html}")