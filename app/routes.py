# app/routes.py
"""路由注册模块"""

from flask import render_template, request
from app.api import register_all_apis

def register_routes(app):
    """注册所有路由"""
    
    # 页面路由
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/admin')
    def admin_page():
        return render_template('admin.html')

    # 请求日志
    @app.before_request
    def log_request():
        app.logger.debug("FLASK REQ %s %s from %s", 
                        request.method, request.path, request.remote_addr)

    # 注册API路由
    register_all_apis(app)