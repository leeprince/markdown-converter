#!/bin/bash
# Markdown转换器一键启动脚本 (Linux/Mac)

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
DEFAULT_PORT=8080
SERVICE_NAME="Markdown转换器"
SCRIPT_NAME="main.py"

# 打印带颜色的消息
print_message() {
    local color=$1
    local message=$2
    echo -e "${color}${message}${NC}"
}

# 检查命令是否存在
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 检查Python是否安装
check_python() {
    if ! command_exists python3; then
        if ! command_exists python; then
            print_message $RED "❌ 未找到Python，请先安装Python"
            exit 1
        else
            PYTHON_CMD="python"
        fi
    else
        PYTHON_CMD="python3"
    fi
}

# 检查依赖是否安装
check_dependencies() {
    print_message $BLUE "🔍 检查依赖..."
    if ! $PYTHON_CMD -c "import flask, win32clipboard, html2text" 2>/dev/null; then
        print_message $YELLOW "❌ 缺少依赖，正在安装..."
        if ! pip install -r requirements.txt; then
            print_message $RED "❌ 依赖安装失败"
            exit 1
        fi
    fi
}

# 检查端口是否被占用
check_port() {
    local port=$1
    if lsof -ti:$port >/dev/null 2>&1; then
        return 1  # 端口被占用
    else
        return 0  # 端口可用
    fi
}

# 查找占用端口的进程
find_process_using_port() {
    local port=$1
    lsof -ti:$port 2>/dev/null | head -1
}

# 终止进程
kill_process() {
    local pid=$1
    if kill -TERM $pid 2>/dev/null; then
        sleep 2
        if kill -0 $pid 2>/dev/null; then
            # 如果进程仍然存在，强制终止
            kill -KILL $pid 2>/dev/null
        fi
        return 0
    else
        return 1
    fi
}

# 启动服务
start_service() {
    local port=$1
    print_message $GREEN "🚀 启动${SERVICE_NAME}服务..."
    print_message $BLUE "📍 端口: $port"
    print_message $BLUE "🌐 访问地址: http://localhost:$port"
    print_message $YELLOW "⚠️  按 Ctrl+C 停止服务"
    echo "----------------------------------------"
    
    PORT=$port $PYTHON_CMD $SCRIPT_NAME
}

# 主函数
main() {
    echo "========================================"
    echo "   Markdown转换器一键启动脚本"
    echo "========================================"
    echo
    
    # 检查Python
    check_python
    
    # 检查main.py是否存在
    if [ ! -f "$SCRIPT_NAME" ]; then
        print_message $RED "❌ 找不到$SCRIPT_NAME文件"
        print_message $RED "请确保在项目根目录下运行此脚本"
        exit 1
    fi
    
    # 检查依赖
    check_dependencies
    
    # 获取端口号
    PORT=${1:-$DEFAULT_PORT}
    
    # 检查端口是否可用
    if check_port $PORT; then
        print_message $GREEN "✅ 端口 $PORT 可用"
        start_service $PORT
    else
        print_message $YELLOW "⚠️  端口 $PORT 被占用"
        
        # 查找占用端口的进程
        PID=$(find_process_using_port $PORT)
        if [ -n "$PID" ]; then
            print_message $BLUE "🔍 发现占用端口的进程: PID $PID"
            echo
            read -p "是否终止占用端口的进程并启动服务? (y/n): " choice
            
            case $choice in
                [Yy]|[Yy][Ee][Ss]|是)
                    print_message $YELLOW "🔄 正在终止进程 $PID..."
                    if kill_process $PID; then
                        print_message $GREEN "✅ 进程已终止"
                        sleep 2
                        
                        # 再次检查端口
                        if check_port $PORT; then
                            print_message $GREEN "✅ 端口 $PORT 现在可用"
                            start_service $PORT
                        else
                            print_message $RED "❌ 端口 $PORT 仍然被占用，请手动处理"
                        exit 1
                        fi
                    else
                        print_message $RED "❌ 无法终止进程，请手动处理"
                        exit 1
                    fi
                    ;;
                *)
                    print_message $RED "❌ 用户取消操作"
                    exit 1
                    ;;
            esac
        else
            print_message $RED "❌ 无法找到占用端口 $PORT 的进程"
            print_message $RED "请手动检查并处理端口占用问题"
            exit 1
        fi
    fi
    
    print_message $GREEN "✅ ${SERVICE_NAME}服务已停止"
}

# 捕获Ctrl+C信号
trap 'echo; print_message $GREEN "✅ ${SERVICE_NAME}服务已停止"; exit 0' INT

# 运行主函数
main "$@"



