# app/api/feedback.py
"""用户反馈 API 接口"""

from flask import request, jsonify

def register_feedback_api(app):
    """注册反馈API路由"""
    
    @app.route('/api/feedback', methods=['POST', 'OPTIONS'])
    def api_feedback():
        if request.method == 'OPTIONS':
            return jsonify({'ok': True}), 200

        data = request.get_json(force=True, silent=True) or {}
        image_path = data.get('image_path')
        predicted_label_idx = data.get('predicted_label_idx')
        predicted_label_text = data.get('predicted_label_text')
        predicted_label = data.get('predicted_label')
        true_label = data.get('true_label')
        comment = data.get('comment', '')

        app.logger.info(f"📝 收到用户反馈:")
        app.logger.info(f"   图片路径：{image_path}")
        app.logger.info(f"   预测标签：{predicted_label_text or predicted_label}")
        app.logger.info(f"   真实标签：{true_label}")
        if comment:
            app.logger.info(f"   用户评论：{comment}")

        if not image_path or not true_label:
            app.logger.error("❌ 缺少必要字段")
            return jsonify({'error': '缺少必要字段 (image_path 或 true_label)'}), 400

        image_path = image_path.replace('\\', '/')

        pred_idx, pred_text = None, None
        try:
            pred_idx = int(predicted_label_idx or predicted_label)
        except (ValueError, TypeError):
            pred_text = str(predicted_label_text or predicted_label or '')

        true_idx, true_text = None, None
        try:
            true_idx = int(true_label)
        except (ValueError, TypeError):
            true_text = str(true_label)

        # 延迟导入并获取数据库服务实例
        from app.services.database_service import DatabaseService
        db_service_instance = DatabaseService(app.config['DATABASE'])
        success = db_service_instance.save_user_feedback(
            image_path=image_path,
            predicted_label_idx=pred_idx,
            predicted_label_text=pred_text,
            true_label_idx=true_idx,
            true_label_text=true_text,
            comment=comment
        )

        if success:
            app.logger.info("✅ 反馈已保存到数据库")
            return jsonify({'message': '反馈已提交，感谢！'}), 200
        else:
            app.logger.error("❌ 数据库写入失败")
            return jsonify({'error': '数据库写入失败'}), 500