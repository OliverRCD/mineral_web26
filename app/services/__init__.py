# app/services/__init__.py
"""业务服务层"""

# 在应用初始化时创建数据库服务实例
def init_db_service(app):
    global db_service
    from app.services.database_service import DatabaseService
    db_service = DatabaseService(app.config['DATABASE'])

# 导出全局实例
from app.services.database_service import db_service

__all__ = ['db_service', 'init_db_service']