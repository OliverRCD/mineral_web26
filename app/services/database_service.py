# app/services/database_service.py
"""数据库服务层"""

import mysql.connector
from mysql.connector import Error
import json
import os

class DatabaseService:
    def __init__(self, db_config):
        self.db_config = db_config
    
    def get_connection(self):
        """获取数据库连接"""
        try:
            params = dict(self.db_config or {})
            params.setdefault('charset', 'utf8mb4')
            params.setdefault('use_unicode', True)
            params.setdefault('connect_timeout', 10)
            
            conn = mysql.connector.connect(**params)
            if conn.is_connected():
                print(f"✅ 成功连接到数据库: {params.get('host')}:{params.get('database')}")
                return conn
        except Error as e:
            print(f"❌ 连接数据库时出错: {e}")
        return None
    
    def save_prediction_request(self, image_path, results, model_used):
        """保存预测请求"""
        conn = self.get_connection()
        if not conn:
            return False
            
        try:
            cursor = conn.cursor()
            top_k_json = json.dumps(results)
            
            if results and isinstance(results, list):
                top_result = max(results, key=lambda x: x.get("confidence", 0))
                predicted_label_text = top_result.get("label_zh", "")
            else:
                predicted_label_text = ""
            
            cursor.execute("""
                INSERT INTO prediction_requests
                (image_path, top_k_results, predicted_label_text, model_used, submitted_at)
                VALUES (%s, %s, %s, %s, NOW())
            """, (image_path, top_k_json, predicted_label_text, model_used))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"保存预测请求失败: {e}")
            conn.rollback()
            return False
        finally:
            if 'cursor' in locals():
                cursor.close()
            conn.close()

    def save_user_feedback(self, image_path, predicted_label_idx, predicted_label_text,
                          true_label_idx, true_label_text, comment):
        """保存用户反馈"""
        conn = self.get_connection()
        if not conn:
            return False
            
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO user_feedback (
                    image_path,
                    predicted_label_idx,
                    predicted_label_text,
                    true_label_idx,
                    true_label_text,
                    user_comment,
                    status,
                    source
                ) VALUES (%s, %s, %s, %s, %s, %s, 'pending', 'web')
            """, (image_path, predicted_label_idx, predicted_label_text,
                  true_label_idx, true_label_text, comment))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            print(f"保存用户反馈失败: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def get_all_feedbacks(self):
        """获取所有反馈"""
        conn = self.get_connection()
        if not conn:
            return None
            
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM user_feedback ORDER BY submitted_at DESC")
            return cursor.fetchall()
        except Exception as e:
            print(f"获取反馈失败: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    def review_feedback(self, fid, action, admin_comment, admin_user):
        """审核反馈"""
        conn = self.get_connection()
        if not conn:
            return False
            
        try:
            cursor = conn.cursor()
            used_for_training = 1 if action == 'approve' else 0
            new_status = 'verified' if action == 'approve' else 'rejected'
            
            cursor.execute("""
                UPDATE user_feedback
                SET status=%s, admin_comment=%s, reviewed_by=%s, reviewed_at=NOW(), used_for_training=%s
                WHERE id=%s
            """, (new_status, admin_comment, admin_user, used_for_training, fid))
            
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            print(f"审核反馈失败: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def get_admin_stats(self, model_path):
        """获取管理统计信息"""
        conn = self.get_connection()
        if not conn:
            return None
            
        try:
            cursor = conn.cursor(dictionary=True)
            current_model = os.path.basename(model_path)

            # 类别分布
            cursor.execute("""
                SELECT true_label_text AS label, COUNT(*) AS count
                FROM user_feedback
                WHERE status = 'verified' AND true_label_text IS NOT NULL AND TRIM(true_label_text) <> ''
                GROUP BY true_label_text
                ORDER BY count DESC
            """)
            class_distribution = cursor.fetchall()

            # 当前模型请求总数
            cursor.execute("SELECT COUNT(*) AS total_requests FROM prediction_requests WHERE model_used = %s",
                         (current_model,))
            current_model_result = cursor.fetchone()
            current_model_requests = current_model_result['total_requests'] if current_model_result else 0

            # 总请求数
            cursor.execute("SELECT COUNT(*) AS total_requests FROM prediction_requests")
            total_result = cursor.fetchone()
            total_prediction_requests = total_result['total_requests'] if total_result else 0

            # 准确率计算
            cursor.execute("SELECT image_path FROM user_feedback WHERE status='verified' AND image_path IS NOT NULL")
            verified_feedbacks = cursor.fetchall()
            verified_basenames = set()
            for fb in verified_feedbacks:
                ip = fb.get('image_path') or ''
                bn = os.path.basename(ip)
                if bn:
                    verified_basenames.add(bn)

            verified_feedback_count = 0
            if verified_basenames:
                cursor.execute("SELECT image_path FROM prediction_requests WHERE model_used = %s", (current_model,))
                pred_rows = cursor.fetchall()
                for pr in pred_rows:
                    pr_path = pr.get('image_path') or ''
                    pr_bn = os.path.basename(pr_path)
                    if pr_bn and pr_bn in verified_basenames:
                        verified_feedback_count += 1

            # 模型分布
            cursor.execute("""
                SELECT model_used AS model, COUNT(*) AS count
                FROM prediction_requests
                WHERE model_used IS NOT NULL AND model_used != ''
                GROUP BY model_used
                ORDER BY count DESC
            """)
            model_distribution = cursor.fetchall()

            accuracy = round((current_model_requests - verified_feedback_count) / current_model_requests, 3) if current_model_requests > 0 else 0
            current_model_usage = round((current_model_requests / total_prediction_requests) * 100, 1) if total_prediction_requests > 0 else 0

            return {
                'class_distribution': class_distribution,
                'model_distribution': model_distribution,
                'accuracy': accuracy,
                'total_requests': total_prediction_requests,
                'current_model': current_model,
                'current_model_usage': current_model_usage,
                'current_model_requests': current_model_requests
            }
        except Exception as e:
            print(f"获取统计数据失败: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    def get_prediction_requests(self):
        """获取预测请求历史"""
        import datetime
        conn = self.get_connection()
        if not conn:
            return None
            
        try:
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT 
                    pr.id,
                    pr.image_path,
                    pr.predicted_label_text as predicted_label,
                    pr.top_k_results,
                    pr.model_used,
                    pr.submitted_at as timestamp
                FROM prediction_requests pr
                WHERE pr.image_path IS NOT NULL
                ORDER BY pr.submitted_at DESC
            """)
            predictions = cursor.fetchall()

            cursor.execute("""
                SELECT 
                    image_path,
                    true_label_text,
                    status,
                    user_comment
                FROM user_feedback
                WHERE status IS NOT NULL
            """)
            feedbacks = cursor.fetchall()

            feedback_dict = {}
            for fb in feedbacks:
                image_path = fb['image_path']
                if image_path:
                    if os.path.isabs(image_path) or 'uploads' in image_path:
                        image_path = os.path.basename(image_path)
                    feedback_dict[image_path] = {
                        'true_label_text': fb['true_label_text'],
                        'status': fb['status'],
                        'user_comment': fb['user_comment']
                    }

            requests = []
            for pred in predictions:
                image_path = pred['image_path']
                if image_path:
                    if os.path.isabs(image_path) or 'uploads' in image_path:
                        image_path = os.path.basename(image_path)

                    feedback = feedback_dict.get(image_path)
                    predicted_mineral = "无"
                    top_k_results = pred.get('top_k_results')
                    if top_k_results:
                        try:
                            results_list = json.loads(top_k_results)
                            if isinstance(results_list, list) and len(results_list) > 0:
                                top_result = max(results_list, key=lambda x: x.get('confidence', 0))
                                predicted_mineral = top_result.get('label_zh', '无')
                        except (json.JSONDecodeError, ValueError) as e:
                            print(f"解析top_k_results失败: {e}")

                    request_item = {
                        'id': pred['id'],
                        'image_path': image_path,
                        'predicted_label': predicted_mineral,
                        'actual_mineral': feedback['true_label_text'] if feedback else "无",
                        'comments': feedback['user_comment'] if feedback else "无",
                        'review_status': feedback['status'] if feedback else "predicted",
                        'timestamp': pred['timestamp'].isoformat() if isinstance(pred['timestamp'], datetime.datetime) else pred['timestamp'],
                        'type': 'feedback' if feedback else 'prediction',
                        'model_used': pred.get('model_used', 'unknown')
                    }
                    requests.append(request_item)

            return requests
        except Exception as e:
            print(f"获取用户请求历史失败: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

# 全局实例将在应用初始化时创建
db_service = None