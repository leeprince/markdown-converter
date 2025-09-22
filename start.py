#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown转换器一键启动脚本
支持端口占用检测和自动处理
"""

import os
import sys
import subprocess
import signal
import time
import socket
from pathlib import Path

# 配置
DEFAULT_PORT = 8080
SERVICE_NAME = "Markdown转换器"
SCRIPT_NAME = "main.py"

def check_port_available(port):
    """检查端口是否可用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
            return True
    except OSError:
        return False

def find_process_using_port(port):
    """查找占用指定端口的进程"""
    try:
        if sys.platform == "win32":
            # Windows系统
            result = subprocess.run(
                f'netstat -ano | findstr :{port}',
                shell=True, capture_output=True, text=True
            )
            if result.stdout:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if f':{port}' in line and 'LISTENING' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            return pid
        else:
            # Linux/Mac系统
            result = subprocess.run(
                f'lsof -ti:{port}',
                shell=True, capture_output=True, text=True
            )
            if result.stdout.strip():
                return result.stdout.strip().split('\n')[0]
    except Exception as e:
        print(f"查找进程时出错: {e}")
    return None

def kill_process(pid):
    """终止指定进程"""
    try:
        if sys.platform == "win32":
            subprocess.run(f'taskkill /F /PID {pid}', shell=True)
        else:
            os.kill(int(pid), signal.SIGTERM)
        return True
    except Exception as e:
        print(f"终止进程失败: {e}")
        return False

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import flask
        import win32clipboard
        import html2text
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请先安装依赖:")
        print("  pip install -r requirements.txt")
        return False

def start_service(port):
    """启动服务"""
    try:
        print(f"🚀 启动{SERVICE_NAME}服务...")
        print(f"📍 端口: {port}")
        print(f"🌐 访问地址: http://localhost:{port}")
        print("⚠️  按 Ctrl+C 停止服务")
        print("-" * 50)
        
        # 启动主程序
        subprocess.run([sys.executable, SCRIPT_NAME], env={**os.environ, 'PORT': str(port)})
        
    except KeyboardInterrupt:
        print(f"\n✅ {SERVICE_NAME}服务已停止")
    except Exception as e:
        print(f"❌ 启动服务失败: {e}")

def main():
    """主函数"""
    print(f"🎯 {SERVICE_NAME}一键启动脚本")
    print("=" * 50)
    
    # 检查当前目录
    if not Path(SCRIPT_NAME).exists():
        print(f"❌ 找不到 {SCRIPT_NAME} 文件")
        print("请确保在项目根目录下运行此脚本")
        sys.exit(1)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 获取端口号
    port = DEFAULT_PORT
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"❌ 无效的端口号: {sys.argv[1]}")
            sys.exit(1)
    
    # 检查端口是否可用
    if check_port_available(port):
        print(f"✅ 端口 {port} 可用")
        start_service(port)
    else:
        print(f"⚠️  端口 {port} 被占用")
        
        # 查找占用端口的进程
        pid = find_process_using_port(port)
        if pid:
            print(f"🔍 发现占用端口的进程: PID {pid}")
            
            # 询问用户是否终止进程
            while True:
                choice = input("是否终止占用端口的进程并启动服务? (y/n): ").lower().strip()
                if choice in ['y', 'yes', '是', 'Y']:
                    print(f"🔄 正在终止进程 {pid}...")
                    if kill_process(pid):
                        print("✅ 进程已终止")
                        time.sleep(1)  # 等待端口释放
                        
                        # 再次检查端口
                        if check_port_available(port):
                            print(f"✅ 端口 {port} 现在可用")
                            start_service(port)
                        else:
                            print(f"❌ 端口 {port} 仍然被占用，请手动处理")
                    else:
                        print("❌ 无法终止进程，请手动处理")
                    break
                elif choice in ['n', 'no', '否', 'N']:
                    print("❌ 用户取消操作")
                    break
                else:
                    print("请输入 y 或 n")
        else:
            print(f"❌ 无法找到占用端口 {port} 的进程")
            print("请手动检查并处理端口占用问题")

if __name__ == "__main__":
    main()



