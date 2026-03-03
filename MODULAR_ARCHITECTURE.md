# 矿物识别后端 - 模块化架构使用指南

## 📁 项目结构

```
mineral_web2/
├── app/                          # 主应用包
│   ├── __init__.py              # 包初始化
│   ├── main.py                  # 应用工厂和启动入口
│   ├── config.py                # 配置管理
│   ├── extensions.py            # Flask 扩展初始化
│   ├── routes.py                # 路由注册
│   ├── api/                     # API 路由模块
│   │   ├── __init__.py
│   │   ├── predict.py          # 预测 API
│   │   ├── feedback.py         # 反馈 API
│   │   └── admin.py            # 管理 API
│   ├── models/                  # 模型管理模块
│   │   ├── __init__.py
│   │   └── predictor_manager.py # 模型管理器（单例模式）
│   ├── services/                # 业务服务层
│   │   ├── __init__.py
│   │   └── database_service.py  # 数据库服务
│   └── utils/                   # 工具模块
│       └── __init__.py
├── run_modern.py                # 现代化启动脚本
├── test_modular_structure.py    # 架构测试脚本
└── templates/                   # HTML 模板
    ├── index.html
    └── admin.html
```

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install flask flask-cors mysql-connector-python torch torchvision pillow waitress
```

### 2. 测试架构
```bash
python test_modular_structure.py
```

### 3. 启动应用
```bash
# 开发环境
python run_modern.py

# 生产环境
FLASK_CONFIG=production python run_modern.py
```

### 4. 访问应用
- 主页：http://localhost:5050
- 管理后台：http://localhost:5050/admin

## 📋 主要改进点

### 1. **模块化设计**
- 功能分离到不同模块，便于维护和扩展
- 清晰的职责划分，每个模块专注于特定功能

### 2. **应用工厂模式**
- 支持开发和生产环境配置
- 通过环境变量灵活切换配置

### 3. **单例模型管理**
- 模型只加载一次，避免重复加载
- 线程安全的模型访问

### 4. **服务层抽象**
- 数据库操作独立封装
- 业务逻辑与路由分离

### 5. **统一配置管理**
- 所有配置集中在 config.py
- 支持多环境配置

## 🔧 配置说明

### 环境变量
- `FLASK_CONFIG`: 配置环境 (development/production)
- 默认：development

### 配置文件 (app/config.py)
- 数据库配置
- 模型路径配置
- 上传文件配置
- 日志级别配置

## 📊 API 接口

### 预测接口
- POST `/api/predict` - 上传图像进行预测
- GET `/uploads/<filename>` - 访问上传的图像

### 反馈接口
- POST `/api/feedback` - 提交用户反馈

### 管理接口
- GET `/api/admin/feedbacks` - 获取所有反馈
- POST `/api/admin/feedbacks/<id>/review` - 审核反馈
- GET `/api/admin/stats` - 获取统计数据
- GET `/api/admin/requests` - 获取请求历史
- GET `/api/debug/model` - 调试模型信息

## ✅ 测试验证

运行测试脚本验证所有模块是否正确加载：
```bash
python test_modular_structure.py
```

预期输出：
```
✓ 配置模块 - 导入成功
✓ 扩展模块 - 导入成功
✓ 模型管理 - 导入成功
✓ 数据库服务 - 导入成功
✓ API 路由 - 导入成功
✓ 主应用 - 导入成功
测试结果：6/6 个模块加载成功
🎉 所有模块配置正确！
```

## 💡 优势对比

### 原架构 vs 新架构

| 特性 | 原架构 | 新架构 |
|------|--------|--------|
| 代码组织 | 单文件 | 模块化 |
| 可维护性 | 较低 | 高 |
| 可扩展性 | 受限 | 灵活 |
| 配置管理 | 分散 | 集中 |
| 模型加载 | 全局变量 | 单例模式 |
| 错误处理 | 不统一 | 完善 |

## 🎯 下一步

1. 测试完整功能流程
2. 根据需要添加新功能
3. 逐步迁移旧 app.py 的功能到新架构

## 📝 注意事项

- 保持原有的 models/predictor.py 不变
- 保持原有的 dataset/mineral_dataset.py 不变
- 数据库配置保持不变
- 模板文件位置不变