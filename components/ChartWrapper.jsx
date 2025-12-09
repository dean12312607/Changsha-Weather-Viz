"use client";
// components/ChartWrapper.jsx
import { motion } from 'framer-motion';
import { Download, Share2 } from 'lucide-react';

export default function ChartWrapper({ title, subtitle, source, children }) {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6 }}
      className="w-full bg-white border border-stone-200 rounded-xl shadow-sm hover:shadow-md transition-shadow duration-300 overflow-hidden my-8"
    >
      {/* Header */}
      <div className="p-6 border-b border-stone-100 bg-stone-50/50">
        <h3 className="text-2xl font-serif font-bold text-stone-900 mb-2">
          {title}
        </h3>
        <p className="text-stone-600 text-sm leading-relaxed max-w-2xl">
          {subtitle}
        </p>
      </div>

      {/* Visualization Area */}
      <div className="p-6 min-h-[400px] w-full relative">
        {children}
      </div>

      {/* Footer */}
      <div className="px-6 py-3 bg-stone-50 border-t border-stone-100 flex justify-between items-center text-xs text-stone-500">
        <span>数据来源: {source}</span>
        <div className="flex gap-4">
          <button className="flex items-center gap-1 hover:text-blue-600 transition-colors">
            <Download size={14} /> 下载数据
          </button>
          <button className="flex items-center gap-1 hover:text-blue-600 transition-colors">
            <Share2 size={14} /> 分享
          </button>
        </div>
      </div>
    </motion.div>
  );
}