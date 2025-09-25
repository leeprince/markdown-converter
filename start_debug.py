#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown转换器调试启动脚本
只保留关键调试日志
"""

import os
import sys
import subprocess
import signal
import time
import socket
from pathlib import Path

def check_port_available(port):
    """检查端口是否可用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
            return True
    except OSError:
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
        print(f"🚀 启动Markdown转换器调试服务...")
        print(f"📍 端口: {port}")
        print(f"🌐 访问地址: http://localhost:{port}")
        print("⚠️  按 Ctrl+C 停止服务")
        print("🔍 调试模式：只显示关键日志")
        print("-" * 50)
        
        # 启动调试版本
        subprocess.run([sys.executable, "main_debug.py"], env={**os.environ, 'PORT': str(port)})
        
    except KeyboardInterrupt:
        print(f"\n✅ Markdown转换器服务已停止")
    except Exception as e:
        print(f"❌ 启动服务失败: {e}")

def main():
    """主函数"""
    print(f"🎯 Markdown转换器调试启动脚本")
    print("=" * 50)
    
    # 检查当前目录
    if not Path("main_debug.py").exists():
        print(f"❌ 找不到 main_debug.py 文件")
        print("请确保在项目根目录下运行此脚本")
        sys.exit(1)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 获取端口号
    port = 8080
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
        print(f"⚠️  端口 {port} 被占用，请使用其他端口")
        print(f"例如: python start_debug.py 8081")

if __name__ == "__main__":
    main()

