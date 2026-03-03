# app/models/__init__.py
"""模型管理模块"""

from .predictor_manager import predictor_manager, init_model

__all__ = ['predictor_manager', 'init_model']