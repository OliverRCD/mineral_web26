# app/api/admin.py
"""管理端 API 接口"""

import os
import json
from flask import request, jsonify
from app.config import Config

def register_admin_api(app):
    """注册管理API路由"""
    
    @app.route('/api/admin/feedbacks', methods=['GET', 'OPTIONS'])
    def api_get_admin_feedbacks():
        if request.method == 'OPTIONS':
            return jsonify({'ok': True}), 200

        app.logger.info("📊 请求获取所有反馈")
        # 延迟导入并获取数据库服务实例
        from app.services.database_service import DatabaseService
        db_service_instance = DatabaseService(app.config['DATABASE'])
        feedbacks = db_service_instance.get_all_feedbacks()
        if feedbacks is not None:
            app.logger.info(f"✅ 成功获取 {len(feedbacks)} 条反馈")
            return jsonify({'feedbacks': feedbacks}), 200
        else:
            app.logger.error("❌ 数据库连接失败")
            return jsonify({'error': '数据库连接失败'}), 500

    @app.route('/api/admin/feedbacks/<int:fid>/review', methods=['POST', 'OPTIONS'])
    def api_admin_review_feedback(fid):
        if request.method == 'OPTIONS':
            return jsonify({'ok': True}), 200

        data = request.get_json(force=True, silent=True) or {}
        action = data.get('action')
        admin_comment = data.get('admin_comment', '')
        admin_user = data.get('admin_user', 'admin')

        if action not in ('approve', 'reject'):
            return jsonify({'error': 'invalid action'}), 400

        # 延迟导入并获取数据库服务实例
        from app.services.database_service import DatabaseService
        db_service_instance = DatabaseService(app.config['DATABASE'])
        success = db_service_instance.review_feedback(fid, action, admin_comment, admin_user)
        if success:
            return jsonify({'message': '更新成功'}), 200
        else:
            return jsonify({'error': '更新失败'}), 500

    @app.route('/api/admin/stats', methods=['GET', 'OPTIONS'])
    def api_admin_stats():
        if request.method == 'OPTIONS':
            return jsonify({'ok': True}), 200

        app.logger.info("📊 请求获取统计数据")
        # 延迟导入并获取数据库服务实例
        from app.services.database_service import DatabaseService
        db_service_instance = DatabaseService(app.config['DATABASE'])
        stats = db_service_instance.get_admin_stats(Config.MODEL_PATH)
        if stats is not None:
            app.logger.info(f"✅ 统计数据：总请求={stats['total_requests']}, 准确率={stats['accuracy']}")
            return jsonify(stats), 200
        else:
            app.logger.error("❌ 获取统计数据失败")
            return jsonify({'error': '获取统计数据失败'}), 500

    @app.route('/api/admin/requests', methods=['GET', 'OPTIONS'])
    def api_admin_requests():
        if request.method == 'OPTIONS':
            return jsonify({'ok': True}), 200

        # 延迟导入并获取数据库服务实例
        from app.services.database_service import DatabaseService
        db_service_instance = DatabaseService(app.config['DATABASE'])
        requests = db_service_instance.get_prediction_requests()
        if requests is not None:
            return jsonify({'requests': requests}), 200
        else:
            return jsonify({'error': '获取数据失败'}), 500

    @app.route('/api/debug/model', methods=['GET'])
    def api_debug_model():
        """调试模型信息"""
        try:
            from app.models import predictor_manager
            predictor = predictor_manager.get_predictor(app)

            model_info = {
                'device': str(predictor.device),
                'num_classes': len(predictor.idx_to_class),
                'model_structure': str(type(predictor.model)),
                'sample_mappings': {}
            }

            for i in range(min(5, len(predictor.idx_to_class))):
                model_info['sample_mappings'][i] = predictor.idx_to_class[i]

            return jsonify(model_info)
        except Exception as e:
            app.logger.exception("调试模型失败")
            return jsonify({'error': str(e)}), 500