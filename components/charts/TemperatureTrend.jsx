// components/charts/TemperatureTrend.jsx
"use client";
import ReactECharts from 'echarts-for-react';

export default function TemperatureTrend() {
  // 模拟长沙50年数据 (实际使用请替换为真实 JSON 数据)
  const years = Array.from({length: 50}, (_, i) => 1974 + i);
  const data = years.map(y => (16 + Math.random() * 2 + (y > 2000 ? 0.8 : 0)).toFixed(1));

  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e7e5e4',
      textStyle: { color: '#333' }
    },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: years,
      axisLine: { lineStyle: { color: '#a8a29e' } },
      axisLabel: { fontFamily: 'Inter' }
    },
    yAxis: {
      type: 'value',
      name: '年平均气温 (°C)',
      scale: true,
      splitLine: { lineStyle: { type: 'dashed', color: '#e7e5e4' } }
    },
    series: [
      {
        name: '长沙平均气温',
        type: 'line',
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 3, color: '#d946ef' }, 
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(217, 70, 239, 0.3)' }, 
              { offset: 1, color: 'rgba(217, 70, 239, 0)' }
            ]
          }
        },
        data: data
      }
    ]
  };

  return <ReactECharts option={option} style={{ height: '400px', width: '100%' }} />;
}