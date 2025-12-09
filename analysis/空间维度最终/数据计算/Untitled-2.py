<!DOCTYPE html>
<html style="height: 100%">
<head>
    <meta charset="utf-8">
    <title>长沙市年均温演化（1974–2024）</title>
    <!-- 引入 ECharts -->
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <!-- jQuery（用于 $.get） -->
    <script src="https://cdn.jsdelivr.net/npm/jquery@3.6.0/dist/jquery.min.js"></script>
    <style>
        body, html {
            margin: 0;
            padding: 0;
            font-family: "Arial", "Microsoft YaHei", sans-serif;
            background-color: #fff;
            color: #333;
        }
        #main {
            width: 100vw;
            height: 100vh;
        }
        .title {
            position: absolute;
            top: 20px;
            left: 50px;
            z-index: 10;
            color: #1a1a1a;
            font-size: 20px;
            font-weight: bold;
            pointer-events: none;
        }
        .source {
            position: absolute;
            bottom: 20px;
            right: 50px;
            color: #999;
            font-size: 12px;
        }
    </style>
</head>

<body style="height: 100%; overflow: hidden;">
    <div class="title">长沙市各行政区年均温变化（1974–2024）</div>
    <div id="main" style="height: 100%"></div>
    <div class="source">数据来源：长沙市气象局 | 风格参考 Our World in Data</div>

    <script type="text/javascript">
        // 初始化图表
        var chartDom = document.getElementById('main');
        var myChart = echarts.init(chartDom);

        // 显示加载动画
        myChart.showLoading();

        // 加载长沙地图 GeoJSON（来自阿里云 DataV）
        const geoUrl = 'https://geo.datav.aliyun.com/areas_v3/bound/430100_full.json';

        // 加载我们导出的温度数据（JSON）
        const dataUrl = 'file:///D:/PythonDrawing/数据计算/changsha_temp_timeline.json'; // 注意：本地文件需启用 CORS 或部署服务器

        Promise.all([
            $.getJSON(geoUrl),
            $.getJSON(dataUrl)
        ]).then(function (results) {
            myChart.hideLoading();

            const geoJson = results[0];
            const timelineData = results[1];  // [{year: 1974, data: [...]}, ...]

            // 注册长沙地图
            echarts.registerMap('Changsha', geoJson);

            // 提取所有年份
            const years = timelineData.map(item => item.year);

            // 定义颜色梯度：OWID 风格 —— 蓝 → 白 → 红
            const colorRange = [
                '#4B88A2',  // 深蓝
                '#7CA8C6',
                '#DDEBF2',
                '#FEE0D2',
                '#DE2D26'   // 深红
            ];

            // 构建选项
            let option;

            // 创建地图系列和条形图系列的时间线
            const seriesMap = years.map(year => ({
                id: 'temp',
                type: 'map',
                name: String(year),
                roam: true,
                map: 'Changsha',
                data: timelineData.find(t => t.year === year)?.data || [],
                universalTransition: true,
                animationDurationUpdate: 1000
            }));

            const seriesBar = years.map(year => ({
                type: 'bar',
                id: 'temp',
                data: timelineData.find(t => t.year === year)?.data || [],
                universalTransition: true,
                animationDurationUpdate: 1000,
                label: {
                    show: true,
                    formatter: '{b}: {c}°C'
                }
            }));

            // 全局配置
            option = {
                baseOption: {
                    timeline: {
                        axisType: 'category',
                        autoPlay: true,
                        playInterval: 1000,
                        data: years,
                        label: {
                            formatter: function(s) { return s + ''; }
                        },
                        left: '10%',
                        right: '10%',
                        bottom: '5%'
                    },
                    title: {
                        text: '',
                        subtext: ''
                    },
                    tooltip: {
                        trigger: 'item',
                        formatter: function(params) {
                            if (params.value) {
                                return `${params.name}<br/>年均温: ${params.value.toFixed(2)}°C (${params.seriesName})`;
                            }
                        }
                    },
                    visualMap: {
                        min: 16.0,
                        max: 20.0,
                        text: ['高温', '低温'],
                        realtime: false,
                        calculable: true,
                        orient: 'vertical',
                        right: '5%',
                        top: 'center',
                        inRange: {
                            color: colorRange
                        }
                    },
                    grid: {
                        right: 50,
                        left: 100,
                        bottom: 100
                    },
                    xAxis: {
                        type: 'value',
                        name: '年均温 (°C)',
                        splitLine: { show: false },
                        axisLabel: { rotate: 30 }
                    },
                    yAxis: {
                        type: 'category'
                    }
                },
                options: years.map((year, idx) => ({
                    title: {
                        subtext: `年份：${year}`
                    },
                    series: [seriesMap[idx]],  // 默认显示地图
                    media: [  // 响应式布局（非必需）
                        { option: {} }
                    ]
                }))
            };

            // 设置初始选项
            myChart.setOption(option);

            // 添加按钮控制：每2秒切换地图和条形图
            let isMap = true;
            setInterval(() => {
                const currentYear = myChart.getOption().timeline[0].currentIndex;
                const newSeries = isMap ? seriesBar[currentYear] : seriesMap[currentYear];
                
                myChart.setOption({
                    series: [newSeries]
                }, true);

                isMap = !isMap;
            }, 2000);

        }).catch(err => {
            console.error("加载失败:", err);
            myChart.hideLoading();
            alert("数据或地图加载失败，请检查路径是否正确。\n提示：本地 file:// 需要开启浏览器安全例外或使用本地服务器。");
        });

        // 绑定窗口大小调整
        window.addEventListener('resize', () => myChart.resize());
    </script>
</body>
</html>
