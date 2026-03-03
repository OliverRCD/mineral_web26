# app/main.py
"""应用工厂和主入口点"""

import os
import logging
from flask import Flask
from flask_cors import CORS
from app.config import config
from app.extensions import cors
from app.models import init_model
from app.routes import register_routes

def create_app(config_name=None):
    """应用工厂函数"""
    if config_name is None:
        config_name = os.getenv('FLASK_CONFIG', 'default')
    
    app = Flask(__name__, 
                static_folder=None, 
                template_folder="../templates")
    
    # 加载配置
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # 初始化扩展
    cors.init_app(app, origins="*", methods=["GET", "POST", "OPTIONS"])
    
    # 配置日志
    configure_logging(app)
    
    # 初始化模型
    init_model(app)
    
    # 注册路由
    register_routes(app)
    
    return app

def configure_logging(app):
    """配置日志"""
    logging.basicConfig(level=getattr(logging, app.config.get('LOG_LEVEL', 'DEBUG')))
    app.logger.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'DEBUG')))

if __name__ == '__main__':
    app = create_app()
    try:
        from waitress import serve
        app.logger.info("使用 waitress 启动（生产/开发均可）")
        serve(app, host='0.0.0.0', port=5050)
    except ImportError:
        app.logger.info("waitress 未安装，使用 Flask 内置服务器")
        app.run(debug=False, host='0.0.0.0', port=5050, use_reloader=False, threaded=False)