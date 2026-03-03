#!/usr/bin/env python3
"""
测试模块化架构是否正常工作
运行此脚本验证所有模块是否正确配置
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试所有模块的导入"""
    print("=" * 50)
    print("开始测试模块化架构...")
    print("=" * 50)
    
    tests = [
        ("配置模块", "app.config", "config"),
        ("扩展模块", "app.extensions", "cors"),
        ("模型管理", "app.models", "predictor_manager"),
        ("数据库服务", "app.services", "db_service"),
        ("API 路由", "app.api", "register_all_apis"),
        ("主应用", "app.main", "create_app"),
    ]
    
    success_count = 0
    
    for module_name, import_path, target in tests:
        try:
            exec(f"from {import_path} import {target}")
            print(f"✓ {module_name} - 导入成功")
            success_count += 1
        except Exception as e:
            print(f"✗ {module_name} - 导入失败：{e}")
    
    print("=" * 50)
    print(f"测试结果：{success_count}/{len(tests)} 个模块加载成功")
    print("=" * 50)
    
    if success_count == len(tests):
        print("\n🎉 所有模块配置正确！")
        print("\n使用方法:")
        print("1. 启动新架构：python run_modern.py")
        print("2. 访问主页：http://localhost:5050")
        print("3. 访问管理后台：http://localhost:5050/admin")
        return True
    else:
        print("\n❌ 部分模块加载失败，请检查配置")
        return False

if __name__ == '__main__':
    success = test_imports()
    sys.exit(0 if success else 1)