# app/models/predictor_manager.py
"""模型管理器 - 单例模式管理预测模型"""

import os
import torch
from threading import Lock
from models.predictor import MineralPredictor

class PredictorManager:
    def __init__(self):
        self._predictor = None
        self._lock = Lock()
    
    def get_predictor(self, app):
        """获取模型实例（线程安全的单例模式）"""
        if self._predictor is None:
            with self._lock:
                if self._predictor is None:
                    self._predictor = self._load_predictor(app)
        return self._predictor
    
    def _load_predictor(self, app):
        """加载模型"""
        # 设置PyTorch线程数
        max_threads = app.config.get('TORCH_NUM_THREADS', 4)
        try:
            torch.set_num_threads(int(max_threads))
            torch.set_num_interop_threads(1)
            torch.backends.mkldnn.enabled = False
        except Exception:
            pass
        
        device = app.config.get('PREDICTOR_DEVICE', 'cpu')
        app.logger.info(f"🎯 使用设备: {device}")
        
        # 检查文件存在性
        model_path = app.config['MODEL_PATH']
        class_mapping_path = app.config['CLASS_MAPPING_PATH']
        
        if not os.path.exists(model_path):
            app.logger.error(f"❌ 模型文件不存在: {model_path}")
            raise FileNotFoundError(f"模型文件不存在: {model_path}")
        if not os.path.exists(class_mapping_path):
            app.logger.error(f"❌ 类别映射文件不存在: {class_mapping_path}")
            raise FileNotFoundError(f"类别映射文件不存在: {class_mapping_path}")
        
        # 创建预测器
        predictor = MineralPredictor(
            model_path=model_path,
            class_mapping_path=class_mapping_path,
            full_mapping_path=app.config.get('FULL_MAPPING_PATH'),
            device=device
        )
        app.logger.info("✅ 模型加载完成")
        return predictor

# 全局实例
predictor_manager = PredictorManager()

def init_model(app):
    """初始化模型（在应用启动时调用）"""
    try:
        predictor_manager.get_predictor(app)
        app.logger.info("✅ 模型初始化完成")
    except Exception as e:
        app.logger.error(f"❌ 模型初始化失败: {e}")
        raise