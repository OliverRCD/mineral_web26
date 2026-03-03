# app/config.py
"""配置管理模块"""

import os

class Config:
    # 数据库配置
    DATABASE = {
        'host': 'localhost',
        'database': 'mineral_db',
        'user': 'root',
        'password': 'sql2008',
        'charset': 'utf8mb4'
    }

    # 模型相关配置
    MODEL_PATH = 'checkpoints/mineral_model1020/mineral_model_epoch50_1020.pth'
    CLASS_MAPPING_PATH = 'checkpoints/mineral_model1020/class_mapping.json'
    FULL_MAPPING_PATH = 'data/classes2062.json'
    PREDICTOR_DEVICE = 'cpu'
    PREDICT_TOP_K = 3
    TORCH_NUM_THREADS = 4

    # 文件上传配置
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    # 日志配置
    LOG_LEVEL = 'DEBUG'

    @staticmethod
    def init_app(app):
        """初始化应用配置"""
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        # 设置环境变量
        os.environ.setdefault("OMP_NUM_THREADS", str(Config.TORCH_NUM_THREADS))
        os.environ.setdefault("MKL_NUM_THREADS", str(Config.TORCH_NUM_THREADS))
        os.environ.setdefault("OPENBLAS_NUM_THREADS", str(Config.TORCH_NUM_THREADS))
        os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(Config.TORCH_NUM_THREADS))
        os.environ.setdefault("NUMEXPR_NUM_THREADS", str(Config.TORCH_NUM_THREADS))

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}