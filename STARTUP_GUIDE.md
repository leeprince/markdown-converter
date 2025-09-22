# 启动脚本使用指南

## 🚀 一键启动脚本说明

项目提供了多种启动方式，支持端口占用检测和自动处理。

## 📁 启动脚本文件

| 文件名 | 平台 | 功能 | 推荐度 |
|--------|------|------|--------|
| `start.py` | 跨平台 | 完整功能，端口检测 | ⭐⭐⭐⭐⭐ |
| `start_simple.bat` | Windows | 简化版，无端口检测 | ⭐⭐⭐⭐ |
| `start.bat` | Windows | 完整功能，端口检测 | ⭐⭐⭐ |
| `start.sh` | Linux/Mac | 完整功能，端口检测 | ⭐⭐⭐⭐⭐ |

## 🎯 推荐使用方式

### 1. Python启动脚本（推荐）
```bash
# 基本使用
python start.py

# 指定端口
python start.py 8081

# 查看帮助
python start.py --help
```

**优势：**
- ✅ 跨平台支持
- ✅ 智能端口检测
- ✅ 自动依赖检查
- ✅ 用户友好的交互

### 2. 系统原生脚本

#### Windows用户
```bash
# 简化版（推荐）
start_simple.bat

# 完整版
start.bat
```

#### Linux/Mac用户
```bash
# 给执行权限
chmod +x start.sh

# 运行脚本
./start.sh
```

## 🔧 功能特性

### 端口占用检测
- 自动检测指定端口是否被占用
- 查找占用端口的进程
- 询问用户是否终止占用进程
- 支持自定义端口号

### 依赖检查
- 自动检查Python环境
- 验证必需依赖是否安装
- 自动安装缺失的依赖

### 错误处理
- 友好的错误提示
- 详细的故障排除建议
- 优雅的退出机制

## 📋 使用示例

### 场景1：正常启动
```bash
$ python start.py
🎯 Markdown转换器一键启动脚本
==================================================
🔍 检查依赖...
✅ 端口 8080 可用
🚀 启动Markdown转换器服务...
📍 端口: 8080
🌐 访问地址: http://localhost:8080
⚠️  按 Ctrl+C 停止服务
```

### 场景2：端口被占用
```bash
$ python start.py
🎯 Markdown转换器一键启动脚本
==================================================
🔍 检查依赖...
⚠️  端口 8080 被占用
🔍 发现占用端口的进程: PID 1234
是否终止占用端口的进程并启动服务? (y/n): y
🔄 正在终止进程 1234...
✅ 进程已终止
✅ 端口 8080 现在可用
🚀 启动Markdown转换器服务...
```

### 场景3：缺少依赖
```bash
$ python start.py
🎯 Markdown转换器一键启动脚本
==================================================
❌ 缺少依赖: No module named 'flask'
请先安装依赖:
  pip install -r requirements.txt
```

## ⚠️ 注意事项

### Windows用户
- 确保Python已添加到PATH环境变量
- 如果遇到编码问题，确保系统支持UTF-8
- 建议使用`start_simple.bat`避免复杂语法问题

### Linux/Mac用户
- 确保脚本有执行权限：`chmod +x start.sh`
- 如果使用conda环境，先激活环境再运行脚本

### 通用注意事项
- 确保在项目根目录下运行脚本
- 端口号范围：1024-65535
- 如果端口被系统服务占用，可能需要管理员权限

## 🔧 故障排除

### 常见问题

1. **脚本无法执行**
   ```bash
   # Linux/Mac: 添加执行权限
   chmod +x start.sh
   
   # Windows: 检查文件关联
   assoc .bat=batfile
   ```

2. **端口检测失败**
   ```bash
   # 手动检查端口
   netstat -ano | findstr :8080  # Windows
   lsof -i :8080                # Linux/Mac
   ```

3. **依赖安装失败**
   ```bash
   # 升级pip
   pip install --upgrade pip
   
   # 使用国内源
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
   ```

4. **权限不足**
   ```bash
   # Windows: 以管理员身份运行
   # Linux/Mac: 使用sudo（不推荐）
   ```

## 💡 高级用法

### 自定义配置
```bash
# 设置环境变量
export PORT=8081
python start.py

# 使用不同Python版本
python3.9 start.py
```

### 后台运行
```bash
# Linux/Mac后台运行
nohup python start.py > output.log 2>&1 &

# Windows后台运行
start /b python start.py
```

### 调试模式
```bash
# 启用详细输出
python start.py --debug
```

## 📞 获取帮助

如果遇到问题，请：

1. 检查Python版本：`python --version`
2. 检查依赖安装：`pip list`
3. 查看错误日志
4. 参考项目README文档
5. 提交Issue到项目仓库

---

**提示：** 推荐使用`python start.py`作为主要启动方式，它提供了最完整的功能和最好的用户体验。
