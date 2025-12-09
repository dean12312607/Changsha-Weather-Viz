import pandas as pd
import json

print("=" * 50)
print("长沙市热岛效应可视化")
print("=" * 50)

# 读取数据
df = pd.read_csv("城郊年度热岛强度.csv", encoding="utf-8-sig")
base_temp = df['城区平均温度'].mean()

# 行政区数据 - 按您指定的颜色顺序排列
regions = ["芙蓉区", "天心区", "岳麓区", "开福区", "雨花区", "望城区", "长沙县"]
years = [2000, 2009, 2016]

hot_island_data = {
    "芙蓉区": [8.98+5.93, 16.99+11.30, 16.29+14.06],
    "天心区": [9.85+3.75, 26.46+10.86, 28.14+9.53],
    "岳麓区": [10.31+3.33, 47.48+16.33, 45.48+8.26],
    "开福区": [6.77+7.61, 27.05+11.83, 32.25+10.86],
    "雨花区": [12.87+7.48, 42.28+30.00, 51.56+21.09],
    "望城区": [6.04+2.61, 27.05+9.39, 32.25+9.89],
    "长沙县": [9.92+2.35, 40.38+12.38, 72.24+31.64]
}

# =================== 图表1 ===================
html1 = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>城郊温度演变</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        body {{ margin: 20px; background: #f8f9fa; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: white; border-radius: 8px; padding: 30px; box-shadow: 0 2px 12px rgba(0,0,0,0.05); }}
        h1 {{ text-align: center; color: #1a1a1a; margin-bottom: 8px; font-weight: 600; }}
        .subtitle {{ text-align: center; color: #666; font-size: 15px; margin-bottom: 30px; }}
        .chart {{ width: 100%; height: 450px; margin: 0 auto; }}
        .data-info {{ text-align: center; color: #1a1a1a; margin: 25px 0 15px; font-size: 16px; font-weight: 500; }}
        .controls {{ text-align: center; margin: 25px 0; padding: 20px; background: #f8f9fa; border-radius: 8px; }}
        .year-display {{ font-size: 22px; color: #3366cc; margin: 10px 0; font-weight: 600; }}
        .slider {{ width: 85%; height: 6px; background: #e0e6ed; border-radius: 3px; margin: 15px auto; }}
        .slider::-webkit-slider-thumb {{ width: 20px; height: 20px; background: #3366cc; border-radius: 50%; cursor: pointer; }}
        .btn-group {{ margin-top: 15px; }}
        button {{ background: #3366cc; color: white; border: none; padding: 10px 20px; margin: 0 8px; border-radius: 6px; cursor: pointer; font-size: 14px; font-weight: 500; }}
        button:hover {{ background: #2a55a3; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>长沙市城郊温度演变轨迹 (1974-2024)</h1>
        <div class="subtitle">数据来源：气象监测历史数据 | 50年平均气温基准线：{base_temp:.1f}°C</div>
        
        <div id="chart1" class="chart"></div>
        
        <div class="data-info" id="dataInfo">城区温度: 17.65°C | 郊区温度: 17.48°C | 热岛强度: 0.16°C</div>
        
        <div class="controls">
            <div class="year-display" id="yearDisplay">1974年</div>
            <input type="range" id="slider" class="slider" min="0" max="50" value="0">
            <div class="btn-group">
                <button onclick="play()">▶ 播放演变</button>
                <button onclick="pause()">⏸ 暂停</button>
                <button onclick="reset()">↺ 重置</button>
            </div>
        </div>
    </div>
    
    <script>
        const chart = echarts.init(document.getElementById('chart1'));
        const years = {json.dumps(df['年份'].astype(str).tolist())};
        const cityTemps = {json.dumps(df['城区平均温度'].tolist())};
        const suburbTemps = {json.dumps(df['郊区平均温度'].tolist())};
        const heatIsland = {json.dumps(df['热岛强度'].tolist())};
        
        let idx = 0;
        let timer = null;
        
        function updateChart(i) {{
            idx = i;
            const displayYears = years.slice(0, i + 1);
            const displayCity = cityTemps.slice(0, i + 1);
            const displaySuburb = suburbTemps.slice(0, i + 1);
            
            document.getElementById('yearDisplay').textContent = years[i] + '年';
            document.getElementById('slider').value = i;
            document.getElementById('dataInfo').innerHTML = 
                `城区温度: ${{cityTemps[i].toFixed(2)}}°C | 郊区温度: ${{suburbTemps[i].toFixed(2)}}°C | 热岛强度: ${{heatIsland[i].toFixed(2)}}°C`;
            
            chart.setOption({{
                backgroundColor: 'transparent',
                xAxis: {{ 
                    data: years,
                    name: '年份',
                    nameLocation: 'middle',
                    nameGap: 30,
                    nameTextStyle: {{ color: '#666', fontSize: 13 }},
                    axisLabel: {{ 
                        interval: 4, 
                        rotate: 45,
                        color: '#666',
                        fontSize: 12
                    }},
                    axisLine: {{ lineStyle: {{ color: '#d9d9d9' }} }},
                    splitLine: {{ show: false }}
                }},
                yAxis: {{ 
                    min: 16.5, 
                    max: 20,
                    name: '温度 (°C)',
                    nameTextStyle: {{ color: '#666', fontSize: 13 }},
                    axisLine: {{ lineStyle: {{ color: '#d9d9d9' }} }},
                    splitLine: {{ 
                        lineStyle: {{ 
                            type: 'dashed',
                            color: '#f0f0f0'
                        }}
                    }},
                    axisLabel: {{ color: '#666', fontSize: 12 }}
                }},
                series: [
                    {{
                        name: '城区温度',
                        type: 'line',
                        data: displayCity,
                        lineStyle: {{ width: 3, color: '#e74c3c' }},
                        itemStyle: {{ color: '#e74c3c' }},
                        symbol: 'circle',
                        symbolSize: 7,
                        emphasis: {{
                            scale: 1.5,
                            itemStyle: {{
                                shadowBlur: 10,
                                shadowColor: 'rgba(231, 76, 60, 0.3)'
                            }}
                        }}
                    }},
                    {{
                        name: '郊区温度',
                        type: 'line',
                        data: displaySuburb,
                        lineStyle: {{ width: 3, color: '#3498db' }},
                        itemStyle: {{ color: '#3498db' }},
                        symbol: 'circle',
                        symbolSize: 7,
                        emphasis: {{
                            scale: 1.5,
                            itemStyle: {{
                                shadowBlur: 10,
                                shadowColor: 'rgba(52, 152, 219, 0.3)'
                            }}
                        }}
                    }}
                ],
                legend: {{
                    data: ['城区温度', '郊区温度'],
                    top: 10,
                    textStyle: {{ color: '#666' }}
                }},
                tooltip: {{
                    trigger: 'axis',
                    backgroundColor: 'rgba(255,255,255,0.98)',
                    borderColor: '#e0e6ed',
                    borderWidth: 1,
                    textStyle: {{ color: '#333' }},
                    formatter: (p) => {{
                        const i = years.indexOf(p[0].name);
                        return `<div style="font-weight:bold;margin-bottom:8px;color:#333;">${{p[0].name}}年</div>
                               <div>${{p[0].marker}}城区温度: <span style="color:#e74c3c;font-weight:bold">${{p[0].value}}°C</span></div>
                               <div>${{p[1].marker}}郊区温度: <span style="color:#3498db;font-weight:bold">${{p[1].value}}°C</span></div>
                               <div style="margin-top:6px;color:#666;">热岛强度: <span style="color:#333;font-weight:bold">${{heatIsland[i].toFixed(2)}}°C</span></div>`;
                    }}
                }}
            }});
        }}
        
        function play() {{ 
            if (timer) clearInterval(timer);
            timer = setInterval(() => {{ 
                idx++; 
                if (idx >= years.length) {{ clearInterval(timer); idx = years.length - 1; }}
                updateChart(idx);
            }}, 300);
        }}
        
        function pause() {{ if (timer) clearInterval(timer); }}
        function reset() {{ pause(); idx = 0; updateChart(0); }}
        
        document.getElementById('slider').addEventListener('input', (e) => {{
            pause();
            updateChart(parseInt(e.target.value));
        }});
        
        updateChart(0);
        window.onresize = () => chart.resize();
    </script>
</body>
</html>"""

with open('图表1_城郊温度演变.html', 'w', encoding='utf-8') as f:
    f.write(html1)

# =================== 图表2 ===================
html2 = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>行政区热岛面积</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        body {{ margin: 20px; background: #f8f9fa; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: white; border-radius: 8px; padding: 30px; box-shadow: 0 2px 12px rgba(0,0,0,0.05); }}
        h1 {{ text-align: center; color: #1a1a1a; margin-bottom: 8px; font-weight: 600; }}
        .subtitle {{ text-align: center; color: #666; font-size: 15px; margin-bottom: 30px; }}
        .chart {{ width: 100%; height: 500px; margin: 0 auto; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>长沙市行政区热岛面积演变分析</h1>
        <div class="subtitle">热岛面积 = 高温区面积 + 极高温区面积 (单位: k㎡)</div>
        <div id="chart2" class="chart"></div>
    </div>
    
    <script>
        const chart = echarts.init(document.getElementById('chart2'));
        const regions = {json.dumps(regions)};
        const years = ['2000', '2009', '2016'];
        const data = {json.dumps([hot_island_data[r] for r in regions])};
        
        // 指定配色方案
        const colors = [
            '#34495e',  // 深蓝灰
            '#fef8e6',  // 米白
            '#95a792',  // 灰绿
            '#86c1d4',  // 浅蓝
            '#bb5a5a',  // 砖红
            '#eaceb4',  // 浅棕
            '#a2738c'   // 紫灰
        ];
        
        chart.setOption({{
            backgroundColor: 'transparent',
            xAxis: {{ 
                data: years,
                name: '观测年份',
                nameLocation: 'middle',
                nameGap: 30,
                nameTextStyle: {{ color: '#666', fontSize: 13 }},
                axisLine: {{ lineStyle: {{ color: '#d9d9d9' }} }},
                axisLabel: {{ color: '#666', fontSize: 13 }},
                splitLine: {{ show: false }}
            }},
            yAxis: {{ 
                name: '热岛面积 (k㎡)',
                nameTextStyle: {{ color: '#666', fontSize: 13 }},
                axisLine: {{ lineStyle: {{ color: '#d9d9d9' }} }},
                splitLine: {{ 
                    lineStyle: {{ 
                        type: 'dashed',
                        color: '#f0f0f0'
                    }}
                }},
                axisLabel: {{ color: '#666', fontSize: 12 }}
            }},
            series: regions.map((region, i) => ({{
                name: region,
                type: 'line',
                data: data[i],
                smooth: false,
                lineStyle: {{ 
                    width: 3,
                    color: colors[i % colors.length],
                    shadowBlur: 6,
                    shadowColor: colors[i % colors.length] + '55'
                }},
                itemStyle: {{ 
                    color: colors[i % colors.length],
                    borderColor: '#fff',
                    borderWidth: 3
                }},
                symbol: 'circle',
                symbolSize: 14,
                emphasis: {{
                    scale: 1.8,
                    itemStyle: {{
                        shadowBlur: 20,
                        shadowColor: colors[i % colors.length] + '88',
                        borderWidth: 4,
                        borderColor: '#fff'
                    }}
                }},
                label: {{
                    show: true,
                    position: 'top',
                    formatter: (params) => {{
                        if (params.dataIndex === 2) {{ // 只显示2016年的标签
                            return params.value.toFixed(1);
                        }}
                        return '';
                    }},
                    fontSize: 11,
                    fontWeight: 'bold',
                    color: '#333'
                }}
            }})),
            legend: {{
                data: regions,
                top: 20,
                type: 'scroll',
                textStyle: {{ color: '#666', fontSize: 12 }},
                pageTextStyle: {{ color: '#999' }},
                pageIconColor: '#999',
                pageIconInactiveColor: '#ccc'
            }},
            tooltip: {{
                trigger: 'axis',
                backgroundColor: 'rgba(255,255,255,0.98)',
                borderColor: '#e0e6ed',
                borderWidth: 1,
                textStyle: {{ color: '#333' }},
                formatter: (params) => {{
                    let result = `<div style="font-weight:bold;margin-bottom:8px;color:#333;">${{params[0].name}}年</div>`;
                    params.forEach(p => {{
                        const color = p.color;
                        result += `<div style="margin-bottom:4px;">
                                  <span style="display:inline-block;width:10px;height:10px;background:${{color}};border-radius:50%;margin-right:6px;"></span>
                                  ${{p.seriesName}}: <span style="color:${{color}};font-weight:bold">${{p.value.toFixed(2)}} k㎡</span>
                                  </div>`;
                    }});
                    return result;
                }}
            }},
            dataZoom: [{{
                type: 'inside',
                xAxisIndex: [0],
                start: 0,
                end: 100
            }}]
        }});
        
        window.onresize = () => chart.resize();
    </script>
</body>
</html>"""

with open('图表2_行政区热岛面积.html', 'w', encoding='utf-8') as f:
    f.write(html2)

# =================== 图表3：使用指定颜色 ===================
# 准备数据
year_data = {}
for year_idx, year in enumerate(years):
    year_data[str(year)] = {region: hot_island_data[region][year_idx] for region in regions}

# 为每个行政区分配指定颜色（从十六进制字符串转换为CSS颜色）
region_colors = {
    "芙蓉区": "#1a4d80",  # 深海军蓝
    "开福区": "#3b7fb0",  # 中天蓝色
    "岳麓区": "#80AAB7",  # 浅灰蓝色
    "雨花区": "#5ca6d0",  # 浅湖蓝色
    "望城区": "#e07f6f",  # 浅珊瑚红
    "天心区": "#c44633",  # 砖红色
    "长沙县": "#900020"   # 勃艮第红
}

html3 = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>热岛面积排名</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        body {{ margin: 20px; background: #f8f9fa; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: white; border-radius: 8px; padding: 30px; box-shadow: 0 2px 12px rgba(0,0,0,0.05); }}
        h1 {{ text-align: center; color: #1a1a1a; margin-bottom: 8px; font-weight: 600; }}
        .subtitle {{ text-align: center; color: #666; font-size: 15px; margin-bottom: 30px; }}
        .chart {{ width: 100%; height: 500px; margin: 0 auto; }}
        .buttons {{ text-align: center; margin: 20px 0; }}
        .btn {{ 
            background: #e9ecef; 
            color: #495057; 
            border: none; 
            padding: 10px 24px; 
            margin: 0 6px; 
            cursor: pointer;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 500;
            transition: all 0.2s;
        }}
        .btn:hover {{ 
            background: #dee2e6;
            transform: translateY(-1px);
        }}
        .btn.active {{ 
            background: #213271; 
            color: white;
            box-shadow: 0 2px 8px rgba(33, 50, 113, 0.2);
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>长沙市行政区热岛面积排名分析</h1>
        <div class="subtitle">基于地表温度等级面积统计数据 | 各行政区使用指定配色</div>
        
        <div class="buttons">
            <button class="btn active" onclick="showYear('2000')">2000年</button>
            <button class="btn" onclick="showYear('2009')">2009年</button>
            <button class="btn" onclick="showYear('2016')">2016年</button>
        </div>
        
        <div id="chart3" class="chart"></div>
    </div>
    
    <script>
        const chart = echarts.init(document.getElementById('chart3'));
        const data = {json.dumps(year_data)};
        
        // 行政区指定颜色
        const regionColors = {json.dumps(region_colors)};
        
        let currentYear = '2000';
        
        function updateChart(year) {{
            currentYear = year;
            const yearData = data[year];
            
            // 按值排序（从大到小）
            const sorted = Object.entries(yearData)
                .sort((a, b) => b[1] - a[1])
                .map(([name, value], idx) => ({{
                    name: name,
                    value: value,
                    rank: idx + 1,
                    color: regionColors[name]
                }}));
            
            const names = sorted.map(d => d.name);
            const values = sorted.map(d => d.value);
            
            const min = Math.min(...values);
            const max = Math.max(...values);
            const avg = values.reduce((a, b) => a + b, 0) / values.length;
            
            // 更新按钮状态
            document.querySelectorAll('.btn').forEach(btn => {{
                btn.classList.toggle('active', btn.textContent.includes(year));
            }});
            
            chart.setOption({{
                backgroundColor: 'transparent',
                grid: {{ 
                    left: '30%', 
                    right: '10%',
                    top: '15%',
                    bottom: '15%'
                }},
                xAxis: {{
                    name: '热岛面积 (k㎡)',
                    nameTextStyle: {{ color: '#666', fontSize: 13 }},
                    axisLine: {{ lineStyle: {{ color: '#d9d9d9' }} }},
                    axisLabel: {{ color: '#666', fontSize: 12 }},
                    splitLine: {{ 
                        lineStyle: {{ 
                            color: '#f0f0f0',
                            type: 'dashed' 
                        }}
                    }}
                }},
                yAxis: {{
                    type: 'category',
                    data: names,
                    inverse: true,
                    axisLine: {{ lineStyle: {{ color: '#d9d9d9' }} }},
                    axisLabel: {{ 
                        color: '#333',
                        fontSize: 13,
                        fontWeight: 500
                    }}
                }},
                series: [{{
                    name: '热岛面积',
                    type: 'bar',
                    data: sorted.map((d, i) => ({{
                        value: d.value,
                        itemStyle: {{
                            color: d.color,
                            borderRadius: [0, 4, 4, 0],
                            shadowColor: 'rgba(0,0,0,0.1)',
                            shadowBlur: 3,
                            shadowOffsetY: 2
                        }}
                    }})),
                    label: {{
                        show: true,
                        position: 'right',
                        formatter: (params) => {{
                            return params.value.toFixed(2) + ' k㎡';
                        }},
                        color: '#333',
                        fontSize: 12,
                        fontWeight: 'bold'
                    }},
                    barWidth: '65%',
                    emphasis: {{
                        itemStyle: {{
                            shadowColor: 'rgba(0,0,0,0.2)',
                            shadowBlur: 6,
                            shadowOffsetY: 3
                        }}
                    }}
                }},
                {{
                    name: '平均值',
                    type: 'line',
                    markLine: {{
                        silent: true,
                        lineStyle: {{
                            color: '#95a5a6',
                            type: 'dashed',
                            width: 1.5
                        }},
                        label: {{
                            show: true,
                            position: 'insideEndTop',
                            formatter: '平均值: ' + avg.toFixed(2) + ' k㎡',
                            color: '#666',
                            fontSize: 11,
                            backgroundColor: 'rgba(255,255,255,0.8)',
                            padding: [3, 6],
                            borderRadius: 3
                        }},
                        data: [{{
                            xAxis: avg,
                            yAxis: '100%'
                        }}],
                        symbol: ['none', 'none']
                    }}
                }}],
                tooltip: {{
                    trigger: 'axis',
                    axisPointer: {{
                        type: 'shadow'
                    }},
                    backgroundColor: 'rgba(255,255,255,0.98)',
                    borderColor: '#e0e6ed',
                    borderWidth: 1,
                    textStyle: {{ color: '#333' }},
                    formatter: (params) => {{
                        const barData = params[0];
                        const d = sorted[barData.dataIndex];
                        const colorHex = d.color;
                        
                        return `<div style="font-weight:bold;margin-bottom:8px;color:#333;">${{year}}年热岛面积排名</div>
                               <div style="margin-bottom:4px;">行政区: <span style="font-weight:bold">${{d.name}}</span></div>
                               <div style="margin-bottom:4px;">排名: <span style="font-weight:bold;color:#213271">第${{d.rank}}位</span></div>
                               <div style="margin-bottom:4px;">配色: <span style="display:inline-block;width:12px;height:12px;background:${{colorHex}};border-radius:2px;vertical-align:middle;margin-right:4px;"></span>${{colorHex}}</div>
                               <div>热岛面积: <span style="font-weight:bold;color:#e74c3c">${{d.value.toFixed(2)}} k㎡</span></div>`;
                    }}
                }}
            }});
        }}
        
        function showYear(year) {{ updateChart(year); }}
        
        updateChart('2000');
        window.onresize = () => chart.resize();
    </script>
</body>
</html>"""

with open('图表3_热岛面积排名.html', 'w', encoding='utf-8') as f:
    f.write(html3)

print("✓ 所有图表生成完成")
print("\n📊 生成文件:")
print("1. 图表1_城郊温度演变.html")
print("2. 图表2_行政区热岛面积.html")  
print("3. 图表3_热岛面积排名.html")
print("\n🎨 图表3指定配色:")
print("="*50)