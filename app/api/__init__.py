# app/api/__init__.py
"""API路由模块"""

from .predict import register_predict_api
from .feedback import register_feedback_api
from .admin import register_admin_api

def register_all_apis(app):
    """注册所有API路由"""
    register_predict_api(app)
    register_feedback_api(app)
    register_admin_api(app)

__all__ = ['register_all_apis']