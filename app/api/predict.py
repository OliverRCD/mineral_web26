# app/api/predict.py
"""预测 API 接口"""

import os
import uuid
from flask import request, jsonify, send_from_directory
from app.models import predictor_manager

def register_predict_api(app):
    """注册预测API路由"""
    
    @app.route('/api/predict', methods=['POST', 'OPTIONS'])
    def api_predict():
        import time
        start_time = time.time()
        
        if request.method == 'OPTIONS':
            return jsonify({'ok': True}), 200

        # 文件验证
        if 'file' not in request.files:
            app.logger.error("❌ 未上传文件")
            return jsonify({'error': '未上传文件'}), 400
            
        file = request.files['file']
        if file.filename == '':
            app.logger.error("❌ 未选择文件")
            return jsonify({'error': '未选择文件'}), 400
            
        ext = file.filename.rsplit('.', 1)[-1].lower()
        if ext not in ['jpg', 'jpeg', 'png']:
            app.logger.error(f"❌ 不支持的文件类型：{ext}")
            return jsonify({'error': '不支持的文件类型'}), 400

        app.logger.info(f"📥 收到上传文件：{file.filename} (类型：{ext})")

        # 保存文件
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        
        try:
            os.chmod(filepath, 0o644)
        except Exception:
            app.logger.debug("chmod failed, continuing")
        
        app.logger.info(f"💾 文件已保存：{filepath}")
            
        normalized_path = filepath.replace('\\', '/')

        # 执行预测
        top_k = app.config.get('PREDICT_TOP_K', 3)
        predict_start = time.time()
        try:
            predictor = predictor_manager.get_predictor(app)
            results = predictor.predict(normalized_path, top_k=top_k)
            predict_time = round(time.time() - predict_start, 3)
            app.logger.info(f"✅ 预测完成 (耗时：{predict_time}s)")
            app.logger.info(f"📊 预测结果:")
            for i, result in enumerate(results, 1):
                app.logger.info(f"   {i}. {result['label_zh']} ({result['label_en']}) - {result['confidence']}%")
        except Exception as e:
            app.logger.exception("❌ 预测过程中发生异常")
            return jsonify({'error': '预测时出错', 'detail': str(e)}), 500

        if isinstance(results, dict) and results.get('error'):
            app.logger.error(f"❌ 模型返回错误：{results.get('error')}")
            return jsonify(results), 400

        # 保存到数据库
        model_used = os.path.basename(app.config['MODEL_PATH'])
        image_url = f"/uploads/{filename}"
        
        # 延迟导入并获取数据库服务实例
        from app.services.database_service import DatabaseService
        db_service_instance = DatabaseService(app.config['DATABASE'])
        db_success = db_service_instance.save_prediction_request(
            image_path=image_url,
            results=results,
            model_used=model_used
        )
        
        if db_success:
            app.logger.info(f"💾 预测结果已保存到数据库")
        else:
            app.logger.warning("⚠️ 数据库保存失败")
        
        # 计算总耗时
        total_time = round(time.time() - start_time, 3)
        app.logger.info(f"✨ 请求处理完成 (总耗时：{total_time}s)")
        app.logger.info("=" * 50)

        return jsonify({
            'success': True,
            'results': results,
            'image_url': image_url
        }), 200

    # 文件访问路由
    @app.route('/uploads/<path:filename>', methods=['GET'])
    def serve_uploaded_file(filename):
        # 使用 app 配置的 UPLOAD_FOLDER 绝对路径
        upload_folder = app.config['UPLOAD_FOLDER']
        # 确保是绝对路径
        if not os.path.isabs(upload_folder):
            upload_folder = os.path.abspath(upload_folder)
        filepath = os.path.join(upload_folder, filename)
        app.logger.debug(f"Serving upload file: {filename} -> {filepath}")
        if not os.path.exists(filepath):
            app.logger.error(f"File not found: {filepath}")
            return jsonify({'error': 'not found'}), 404
        return send_from_directory(upload_folder, filename)