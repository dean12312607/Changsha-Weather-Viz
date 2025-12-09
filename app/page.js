import ChartWrapper from '@/components/ChartWrapper';
import TemperatureTrend from '@/components/charts/TemperatureTrend';
import { CloudSun } from 'lucide-react';

export default function Home() {
  return (
    <div className="min-h-screen bg-[#fcfcfc] text-stone-800 font-sans selection:bg-blue-100">
      {/* 1. 顶部导航栏 */}
      <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-stone-200">
        <div className="max-w-5xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2 font-serif font-bold text-xl tracking-tight text-stone-900">
            <CloudSun className="text-blue-600" size={24} />
            <span>Changsha<span className="text-blue-600">Climate</span></span>
          </div>
          <div className="text-xs font-medium text-stone-500 uppercase tracking-wider border border-stone-200 px-2 py-1 rounded-md">
            CS-DATA / 1974-2024
          </div>
        </div>
      </nav>

      <main className="max-w-5xl mx-auto px-6 py-12">
        {/* 2. 标题区 (Hero Section) */}
        <section className="mb-20 mt-10">
          <h5 className="text-blue-600 font-bold uppercase tracking-widest text-xs mb-4">
            气候报告 / Climate Report
          </h5>
          <h1 className="text-4xl md:text-6xl font-serif font-bold text-stone-900 leading-[1.1] mb-6">
            火炉的变迁：<br/>
            长沙近五十年气象全景
          </h1>
          <p className="text-lg md:text-xl text-stone-600 max-w-3xl leading-relaxed">
            虽然“火炉”的称号依然存在，但数据表明，长沙的气候模式正在发生微妙而深刻的变化。
            从极端高温天数的增加到降水分布的偏移，我们通过可视化为您解读这座城市半个世纪的呼吸。
          </p>
        </section>

        {/* 3. 数据可视化区块 - 气温 */}
        <section className="mb-24">
          <div className="flex flex-col lg:flex-row gap-12 mb-8">
            {/* 左侧：文字解读 */}
            <div className="lg:w-1/3 pt-4">
              <h2 className="text-2xl md:text-3xl font-serif font-bold mb-4 text-stone-800">
                升温趋势明显
              </h2>
              <div className="prose prose-stone text-stone-600 leading-relaxed">
                <p className="mb-4">
                  自1980年代以来，长沙的年平均气温呈现波动上升趋势。特别是在过去十年中，
                  超过35°C的高温天数显著增加，这与全球变暖的大背景高度吻合。
                </p>
                <div className="bg-orange-50 border-l-4 border-orange-400 p-4 my-4 rounded-r-md">
                  <span className="block text-orange-800 text-sm font-bold mb-1">关键洞察</span>
                  <span className="text-orange-700 text-sm">
                    2013年与2022年为历史峰值，年均温突破了历史记录。
                  </span>
                </div>
              </div>
            </div>
            
            {/* 右侧：图表组件 */}
            <div className="lg:w-2/3">
              <ChartWrapper 
                title="长沙市年平均气温变化 (1974-2024)" 
                subtitle="数据基于长沙国家基准气候站观测记录，显示了明显的波动上升趋势。灰色虚线代表线性拟合趋势。"
                source="中国气象局 / 湖南省气象服务中心"
              >
                {/* 这里引入我们在代码 B 里写的组件 */}
                <TemperatureTrend />
              </ChartWrapper>
            </div>
          </div>
        </section>

        {/* 4. 预留区块 (未来放降雨量) */}
        <section className="border-t border-stone-200 pt-16">
          <div className="text-center opacity-60 hover:opacity-100 transition-opacity duration-500">
            <h3 className="text-stone-400 font-serif text-xl mb-2">更多维度即将上线</h3>
            <p className="text-stone-400 text-sm">降水量 · 相对湿度 · 日照时长</p>
          </div>
        </section>
      </main>

      {/* 5. 页脚 */}
      <footer className="bg-stone-50 py-12 border-t border-stone-200 mt-20">
        <div className="max-w-5xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center text-stone-500 text-sm">
          <p>© 2024 长沙气象科普项目</p>
          <p className="mt-2 md:mt-0">Inspired by <span className="font-serif italic text-stone-700">Our World in Data</span></p>
        </div>
      </footer>
    </div>
  );
}