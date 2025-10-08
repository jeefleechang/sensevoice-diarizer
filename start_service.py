#!/usr/bin/env python3
"""
说话人分离服务启动器
支持启动API服务或Web界面
"""

import os
import sys
import subprocess
import time
import requests
import webbrowser
from pathlib import Path

def check_dependencies():
    """检查依赖"""
    print("=== 检查依赖 ===")
    
    required_modules = [
        'flask',
        'requests',
        'werkzeug'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"  + {module} 已安装")
        except ImportError:
            print(f"  - {module} 未安装")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n需要安装的模块: {', '.join(missing_modules)}")
        print("请运行: pip install " + " ".join(missing_modules))
        return False
    
    return True

def check_system_files():
    """检查系统文件"""
    print("\n=== 检查系统文件 ===")
    
    required_files = [
        'hybrid_transcription_service.py',
        'config_manager.py',
        'transcription_service.py',
        'config.yaml'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"  + {file} 存在")
        else:
            print(f"  - {file} 不存在")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n缺少的文件: {', '.join(missing_files)}")
        return False
    
    return True

def start_api_service():
    """启动API服务"""
    print("\n=== 启动API服务 ===")
    
    try:
        # 启动服务
        process = subprocess.Popen([
            sys.executable, 'speaker_diarization_api.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 等待服务启动
        print("  + 正在启动API服务...")
        time.sleep(5)
        
        # 检查服务是否启动成功
        try:
            response = requests.get('http://localhost:5000/api/health', timeout=5)
            if response.status_code == 200:
                print("  + API服务启动成功!")
                print("  + API地址: http://localhost:5000")
                print("  + 健康检查: http://localhost:5000/api/health")
                
                # 显示API信息
                health_data = response.json()
                print(f"  + 版本: {health_data.get('version')}")
                print(f"  + 支持的方法: {', '.join(health_data.get('supported_methods', []))}")
                
                return process
            else:
                print(f"  - API服务启动失败: HTTP {response.status_code}")
                return None
        except requests.exceptions.RequestException:
            print("  - API服务启动失败: 无法连接到服务")
            return None
            
    except Exception as e:
        print(f"  - 启动异常: {e}")
        return None

def start_web_interface():
    """启动Web界面"""
    print("\n=== 启动Web界面 ===")
    
    try:
        # 启动服务
        process = subprocess.Popen([
            sys.executable, 'web_interface.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 等待服务启动
        print("  + 正在启动Web界面...")
        time.sleep(5)
        
        # 检查服务是否启动成功
        try:
            response = requests.get('http://localhost:5000', timeout=5)
            if response.status_code == 200:
                print("  + Web界面启动成功!")
                print("  + 访问地址: http://localhost:5000")
                
                # 自动打开浏览器
                try:
                    webbrowser.open('http://localhost:5000')
                    print("  + 已自动打开浏览器")
                except:
                    print("  + 请手动打开浏览器访问: http://localhost:5000")
                
                return process
            else:
                print(f"  - Web界面启动失败: HTTP {response.status_code}")
                return None
        except requests.exceptions.RequestException:
            print("  - Web界面启动失败: 无法连接到服务")
            return None
            
    except Exception as e:
        print(f"  - 启动异常: {e}")
        return None

def show_menu():
    """显示菜单"""
    print("\n=== 说话人分离服务启动器 ===")
    print("请选择启动方式:")
    print("1. API服务 - 提供REST API接口")
    print("2. Web界面 - 提供浏览器界面")
    print("3. 测试API客户端 - 运行API客户端演示")
    print("4. 退出")
    
    while True:
        try:
            choice = input("\n请输入选择 (1-4): ").strip()
            
            if choice == '1':
                return 'api'
            elif choice == '2':
                return 'web'
            elif choice == '3':
                return 'client'
            elif choice == '4':
                return 'exit'
            else:
                print("无效选择，请输入1-4")
        except KeyboardInterrupt:
            print("\n\n用户取消")
            return 'exit'

def run_api_client_demo():
    """运行API客户端演示"""
    print("\n=== 运行API客户端演示 ===")
    
    try:
        # 检查API服务是否运行
        try:
            response = requests.get('http://localhost:5000/api/health', timeout=2)
            if response.status_code != 200:
                print("  - API服务未运行，请先启动API服务")
                return
        except requests.exceptions.RequestException:
            print("  - API服务未运行，请先启动API服务")
            return
        
        # 运行客户端演示
        subprocess.run([sys.executable, 'speaker_diarization_client.py'])
        
    except Exception as e:
        print(f"  - 运行演示失败: {e}")

def show_service_info():
    """显示服务信息"""
    print("\n=== 服务信息 ===")
    print("说话人分离服务支持以下方法:")
    print("  [高级] advanced - 高级方法 (CAM++/3D-Speaker)")
    print("  [快速] keyword_matching - 关键词匹配")
    print("  [混合] hybrid - 混合方法")
    print("\n服务特点:")
    print("  + 多种说话人分离方法")
    print("  + 自动回退机制")
    print("  + 多种输出格式")
    print("  + 音量分析")
    print("  + 情感识别")
    print("  + 时间戳标记")

def main():
    """主函数"""
    print("=== 说话人分离服务启动器 ===")
    
    # 检查依赖
    if not check_dependencies():
        print("\n请先安装必要的依赖")
        return
    
    # 检查系统文件
    if not check_system_files():
        print("\n请确保所有系统文件都存在")
        return
    
    # 显示服务信息
    show_service_info()
    
    # 显示菜单
    while True:
        choice = show_menu()
        
        if choice == 'exit':
            print("\n感谢使用!")
            break
        elif choice == 'api':
            process = start_api_service()
            if process:
                try:
                    print(f"\n=== API服务运行中 ===")
                    print("按 Ctrl+C 停止服务")
                    process.wait()
                except KeyboardInterrupt:
                    print(f"\n=== 停止API服务 ===")
                    process.terminate()
                    process.wait()
                    print("  + API服务已停止")
        elif choice == 'web':
            process = start_web_interface()
            if process:
                try:
                    print(f"\n=== Web界面运行中 ===")
                    print("按 Ctrl+C 停止服务")
                    process.wait()
                except KeyboardInterrupt:
                    print(f"\n=== 停止Web界面 ===")
                    process.terminate()
                    process.wait()
                    print("  + Web界面已停止")
        elif choice == 'client':
            run_api_client_demo()

if __name__ == "__main__":
    main()
