# Markdown 转换服务

一个专为AI工具输出设计的HTML到Markdown转换器，支持一键安装依赖。

## 🚀 快速开始

### 方法一：Python虚拟环境（推荐）
```bash
# 克隆项目
git clone <项目地址>
cd markdown-converter

# 创建虚拟环境
python -m venv venv

# 激活环境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 运行服务
python main.py

# 退出激活环境
deactivate
```

### 方法二：Conda环境
```bash
# 克隆项目
git clone <项目地址>
cd markdown-converter

# 创建并激活conda环境
conda env create -f environment.yml
# 激活环境。 列出所有环境：conda env list。 删除环境：conda env remove -n markdown-converter
conda activate markdown-converter

# 运行服务
python main.py
```

> 💡 **环境选择建议**：
> - **新手用户**：推荐使用Python虚拟环境（方法一）
> - **数据科学用户**：推荐使用Conda环境（方法二）
> - **详细对比**：查看 [环境管理指南](ENVIRONMENT_GUIDE.md)

## 📦 项目依赖

项目包含以下依赖文件：
- `requirements.txt` - pip依赖列表
- `environment.yml` - conda环境配置

### 主要依赖
- **Flask** (2.3.3) - Web框架
- **pywin32** (306) - Windows剪贴板操作
- **html2text** (2020.1.16) - HTML转Markdown

---

## 🧰 详细安装指南

### 1. 打开终端
- 启动您的IDE或命令行工具
- 导航到项目目录

### 2. 安装依赖

#### 使用 pip（推荐）
```bash
# 安装所有依赖
pip install -r requirements.txt

# 验证安装
pip list | findstr "html2text"
```

#### 使用 conda
```bash
# 创建环境并安装依赖
conda env create -f environment.yml
conda activate markdown-converter
```

> ✅ 验证安装成功：
> ```bash
> pip list | findstr "html2text"
> ```

---

## 📂 项目结构

```
markdown-converter/
├── main.py                    # 主程序文件
├── requirements.txt           # pip依赖文件
├── environment.yml           # conda环境配置
├── start.py                   # Python启动脚本（跨平台，推荐）
├── start.bat                  # Windows批处理启动脚本
├── start_simple.bat           # Windows简化启动脚本
├── start.sh                   # Linux/Mac shell启动脚本
├── test_code_block.py         # 代码块处理测试脚本
├── README.md                 # 项目说明
├── ENVIRONMENT_GUIDE.md      # 环境管理详细指南
├── QUICK_REFERENCE.md        # 快速参考手册
├── STARTUP_GUIDE.md          # 启动脚本使用指南
├── BUGFIX_NOTES.md           # 问题修复记录
└── templates/
    └── index.html            # 前端页面
```

## 🏃‍♂️ 运行服务

### 方法一：一键启动脚本（推荐）

#### Windows用户
```bash
# 双击运行或命令行执行
start_simple.bat

# 或指定端口
start_simple.bat 8081
```

#### Linux/Mac用户
```bash
# 给脚本执行权限
chmod +x start.sh

# 运行脚本
./start.sh

# 或指定端口
./start.sh 8081
```

#### 跨平台Python脚本
```bash
# 使用Python启动脚本（推荐）
python start.py

# 或指定端口
python start.py 8081
```

### 方法二：手动启动
```bash
# 确保在项目目录中
cd markdown-converter

# 运行服务
python main.py
```

### 方法三：测试验证（推荐）
```bash
# 在启动服务前，先运行测试验证修复效果
python test_code_block.py

# 测试通过后再启动服务
python start.py
```

**测试内容：**
- ✅ C代码中的 `<` 和 `>` 符号保留
- ✅ HTML标签正确清理
- ✅ 代码块格式完整
- ✅ 比较运算符正确处理

### 方法四：调试模式（问题排查）
```bash
# 启动调试版本，只显示关键日志
python start_debug.py

# 或指定端口
python start_debug.py 8081
```

**调试功能：**
- 🔍 只显示关键调试信息
- 📝 代码块处理详细日志
- 🐛 便于问题排查和分析

### 预期输出
```
🚀 Markdown转换服务已启动（AI输出兼容版 - 一键自动转换）
👉 访问 http://localhost:8080 查看界面
⚠️ 从AI输出复制内容后，直接点击页面按钮即可自动转换
* Running on http://127.0.0.1:8080
```

---

## 🧪 测试全流程（关键验证）

### 步骤 1：准备测试内容
1. 打开任意 AI 聊天工具（如通义千问网页版）
2. 复制一段包含标题的回答，例如：
   ```
   ## 如何学习Python？
   
   学习Python的三个步骤：
   1. 基础语法
   2. 项目实践
   3. 深入学习
   ```

### 步骤 2：使用转换服务
1. 浏览器访问：`http://localhost:8080`
2. 在文本框中按 `Ctrl+V` 粘贴刚才复制的内容
3. 页面应显示：
   - 状态变为 "✅ 检测到粘贴内容，准备转换"
   - "转换为Markdown" 按钮变为可点击

4. 点击 **"转换为Markdown"** 按钮
5. 等待几秒后，文本框内容应变为包含 `##` 的 Markdown 源码

6. 点击 **"复制转换后内容"** 按钮

### 步骤 3：验证效果
1. 打开 **Sublime Text**
2. `Ctrl+V` 粘贴
3. **预期结果**：能看到 `## 如何学习Python？` 等原始 Markdown 语法

4. 打开 **Typora**
5. `Ctrl+V` 粘贴
6. **预期结果**：渲染正常，切换源码模式也能看到 `##` 语法

---

## 🔧 常见问题排查

| 问题 | 解决方案 |
|------|----------|
| `ModuleNotFoundError` | 确认虚拟环境已激活，或使用 `conda activate markdown-converter` |
| 端口被占用 | 修改 `main.py` 中的 `port=8080` 为 `port=8081` |
| 无法读取CF_HTML | 确保是从支持HTML复制的AI工具复制（非纯文本） |
| 页面空白 | 检查 `templates/index.html` 路径是否正确 |
| 依赖安装失败 | 尝试升级pip：`pip install --upgrade pip` |
| 代码块内容被截断 | 已修复：代码中的`<`和`>`符号现在会被正确保留 |

---

## 💡 使用技巧（提升效率）

### 1. 创建启动脚本（可选）
新建 `start.bat` 文件：
```bat
@echo off
call conda activate markdown-converter
cd /d C:\Users\%USERNAME%\Documents\markdown-converter
python main.py
pause
```

双击即可一键启动。

### 2. 开机自启（进阶）
将 `start.bat` 发送到：
```
C:\Users\你的用户名\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
```

---

## ✅ 最终确认

现在您的项目已包含完整的依赖管理：

1. **依赖文件**：`requirements.txt` 和 `environment.yml`
2. **一键安装**：`pip install -r requirements.txt`
3. **运行服务**：`python main.py`
4. **浏览器访问**：`http://localhost:8080`

其他人克隆项目后，只需运行 `pip install -r requirements.txt` 即可一键安装所有依赖！

## 📋 依赖文件说明

- **requirements.txt**: 标准Python依赖文件，适用于pip安装
- **environment.yml**: Conda环境配置文件，支持conda环境管理
- **README.md**: 包含详细的安装和使用说明

现在您的项目已经具备了完整的依赖管理功能，其他人可以轻松克隆并运行！