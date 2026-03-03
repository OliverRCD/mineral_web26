# 矿物识别后端 - 服务管理指南

## 🚀 启动服务

### 方法 1：使用 run_modern.py（推荐开发环境）

```bash
python run_modern.py
```

**特点：**
- ✅ 自动加载开发配置
- ✅ 启用 debug 模式
- ✅ 支持热重载
- ❌ 不适合生产环境

**输出示例：**
```
🚀 启动矿物识别后端服务...
🔧 配置环境：development
📍 服务地址：http://0.0.0.0:5050
📊 管理页面：http://0.0.0.0:5050/admin
 * Running on http://127.0.0.1:5050
```

---

### 方法 2：使用 start.sh 脚本（一键启动）

```bash
./start.sh
```

**特点：**
- ✅ 自动检查 Python 环境
- ✅ 自动激活虚拟环境
- ✅ 启动前自动测试模块
- ✅ 友好的错误提示

---

### 方法 3：Production 模式（推荐生产环境）

```bash
FLASK_DEBUG=0 python -c "from app.main import create_app; app = create_app('production'); app.run(host='0.0.0.0', port=5050, threaded=True)"
```

或使用：

```bash
python run_modern.py &
```

**特点：**
- ✅ 关闭 debug 模式
- ✅ 性能更好
- ✅ 支持多线程
- ❌ 不支持热重载

---

### 方法 4：使用 Waitress（生产级 WSGI 服务器）

```bash
# 直接运行 main.py（会使用 waitress）
python app/main.py
```

**特点：**
- ✅ 生产级性能
- ✅ 稳定性高
- ✅ 跨平台支持
- ⚠️ 需要安装 waitress：`pip install waitress`

---

## 🛑 停止服务

### 方法 1：终止占用端口的进程（推荐）

```bash
# 一键杀死占用 5050 端口的所有进程
lsof -ti :5050 | xargs kill -9
```

**说明：**
- `lsof -ti :5050` - 查找占用 5050 端口的进程 ID
- `xargs kill -9` - 强制终止这些进程
- ✅ 最彻底、最可靠的方法

---

### 方法 2：手动查找并杀死进程

```bash
# 1. 查找占用端口的进程
lsof -i :5050

# 2. 找到进程 ID（PID），然后杀死它
kill -9 <PID>

# 例如：kill -9 12345
```

---

### 方法 3：如果是后台运行的进程

```bash
# 查看所有 Python 进程
ps aux | grep python

# 找到对应的进程后杀死
kill -9 <PID>
```

---

### 方法 4：如果在终端前台运行

直接按 `Ctrl + C` 即可停止服务。

---

## 📋 快速操作命令

### 重启服务（开发环境）

```bash
# 1. 停止服务
lsof -ti :5050 | xargs kill -9

# 2. 等待 1 秒
sleep 1

# 3. 启动服务
python run_modern.py
```

### 重启服务（生产环境）

```bash
# 1. 停止服务
lsof -ti :5050 | xargs kill -9

# 2. 等待 1 秒
sleep 1

# 3. 启动服务
FLASK_DEBUG=0 python -c "from app.main import create_app; app = create_app('production'); app.run(host='0.0.0.0', port=5050, threaded=True)" &
```

---

## 🔍 检查服务状态

### 查看端口是否被占用

```bash
# 查看 5050 端口的占用情况
lsof -i :5050
```

**输出示例：**
```
COMMAND   PID   USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
Python  12345 oliver    6u  IPv4 0x1234      0t0  TCP *:mmcc (LISTEN)
```

如果没有任何输出，说明端口未被占用，服务已停止。

---

### 测试服务是否可访问

```bash
# 测试健康检查接口
curl http://localhost:5050/api/predict -X OPTIONS

# 应该返回：{"ok": true}
```

---

## ⚡ 常见问题解决

### Q1: 端口已被占用 (Address already in use)

**解决方案：**
```bash
lsof -ti :5050 | xargs kill -9
sleep 1
python run_modern.py
```

---

### Q2: 服务启动后立即退出

**可能原因：**
- 模型文件不存在
- 数据库连接失败
- 配置文件错误

**排查步骤：**
1. 查看详细错误日志
2. 检查模型文件路径：`checkpoints/mineral_model1020/`
3. 检查数据库配置：`app/config.py`
4. 确保依赖已安装：`pip install -r requirements.txt`

---

### Q3: 无法访问上传的图片

**确保 UPLOAD_FOLDER 配置正确：**
```python
# app/config.py
UPLOAD_FOLDER = 'uploads'

# 在 serve_uploaded_file 中使用绝对路径
upload_folder = os.path.abspath(app.config['UPLOAD_FOLDER'])
```

---

## 🎯 最佳实践建议

### 开发环境
- 使用 `python run_modern.py`
- 启用 debug 模式便于调试
- 利用热重载特性快速迭代

### 生产环境
- 使用 Production 模式或 Waitress
- 关闭 debug 模式
- 使用进程管理工具（如 supervisor、systemd）
- 配置日志记录
- 设置合理的超时和并发数

### 测试环境
- 使用独立的测试数据库
- 可以复用开发环境的启动方式
- 添加测试专用的日志级别

---

## 📝 环境变量配置

可以通过环境变量灵活配置服务：

```bash
# 设置配置环境
export FLASK_CONFIG=production

# 设置模型路径
export MODEL_PATH=/path/to/model.pth

# 设置数据库
export DB_HOST=localhost
export DB_NAME=mineral_db
export DB_USER=root
export DB_PASSWORD=your_password

# 启动服务
python run_modern.py
```

---

## 💡 提示

1. **定期清理 uploads 目录**：避免磁盘空间不足
2. **监控日志文件**：及时发现和解决问题
3. **备份重要数据**：定期备份数据库和模型文件
4. **使用进程管理工具**：生产环境推荐使用 supervisor 或 systemd 管理服务

---

**最后更新：** 2026-03-03
**适用版本：** 模块化架构 v1.0
