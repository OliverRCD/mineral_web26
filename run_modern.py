#!/usr/bin/env python3
# run_modern.py - 现代化启动脚本

import os
import sys

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.main import create_app

if __name__ == '__main__':
    # 可以通过环境变量设置配置
    config_name = os.getenv('FLASK_CONFIG', 'development')
    app = create_app(config_name)
    
    print("🚀 启动矿物识别后端服务...")
    print(f"🔧 配置环境: {config_name}")
    print(f"📍 服务地址: http://0.0.0.0:5050")
    print(f"📊 管理页面: http://0.0.0.0:5050/admin")
    
    app.run(debug=True, host='0.0.0.0', port=5050)