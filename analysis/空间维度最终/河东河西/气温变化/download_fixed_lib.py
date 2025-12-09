# download_fixed_lib.py
import requests
import os

base_dir = r"D:\PythonDrawing\3D_长沙气温可视化\lib"
os.makedirs(base_dir, exist_ok=True)

urls = {
    "echarts.min.js": "https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js",
    "echarts-gl.min.js": "https://cdn.jsdelivr.net/npm/echarts-gl@2.0.6/dist/echarts-gl.min.js"
}

for filename, url in urls.items():
    filepath = os.path.join(base_dir, filename)
    print(f"📥 下载 {filename} ...")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"✅ 成功保存: {filepath}")
    except Exception as e:
        print(f"❌ 失败: {e}")

print("🎉 所有文件下载完成！请重启服务器。")
