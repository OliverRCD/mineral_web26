#!/bin/bash
# start.sh - 快速启动脚本

echo "🚀 启动矿物识别后端服务..."
echo ""

# 检查 Python 环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未找到"
    exit 1
fi

# 检查虚拟环境
if [ -d ".venv" ]; then
    echo "✅ 检测到虚拟环境，正在激活..."
    source .venv/bin/activate
fi

# 测试模块加载
echo "📦 测试模块加载..."
python test_modular_structure.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 所有模块加载成功！"
    echo ""
    echo "准备启动应用..."
    echo ""
    
    # 启动应用
    python run_modern.py
else
    echo ""
    echo "❌ 模块加载失败，请检查配置"
    exit 1
fi