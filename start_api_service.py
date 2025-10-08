#!/usr/bin/env python3
"""
说话人分离API服务启动脚本
"""

import os
import sys
import subprocess
import time
import requests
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
        'speaker_diarization_api.py',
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
        print("  + 正在启动服务...")
        time.sleep(5)
        
        # 检查服务是否启动成功
        try:
            response = requests.get('http://localhost:5000/api/health', timeout=5)
            if response.status_code == 200:
                print("  + 服务启动成功!")
                print("  + 服务地址: http://localhost:5000")
                print("  + API文档: http://localhost:5000/api/health")
                
                # 显示API信息
                health_data = response.json()
                print(f"  + 版本: {health_data.get('version')}")
                print(f"  + 支持的方法: {', '.join(health_data.get('supported_methods', []))}")
                
                return process
            else:
                print(f"  - 服务启动失败: HTTP {response.status_code}")
                return None
        except requests.exceptions.RequestException:
            print("  - 服务启动失败: 无法连接到服务")
            return None
            
    except Exception as e:
        print(f"  - 启动异常: {e}")
        return None

def show_api_info():
    """显示API信息"""
    print("\n=== API服务信息 ===")
    print("服务地址: http://localhost:5000")
    print("\n主要接口:")
    print("  GET  /api/health - 健康检查")
    print("  GET  /api/methods - 获取支持的说话人分离方法")
    print("  POST /api/transcribe - 音频转写")
    print("  GET  /api/download/{task_id}/{format} - 下载结果")
    print("\n支持的说话人分离方法:")
    print("  advanced - 高级方法 (CAM++/3D-Speaker)")
    print("  keyword_matching - 关键词匹配")
    print("  hybrid - 混合方法")
    print("\n使用示例:")
    print("  python speaker_diarization_client.py")

def test_api_service():
    """测试API服务"""
    print("\n=== 测试API服务 ===")
    
    try:
        # 测试健康检查
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            print("  + 健康检查通过")
            
            # 测试获取方法
            response = requests.get('http://localhost:5000/api/methods', timeout=5)
            if response.status_code == 200:
                print("  + 获取方法接口正常")
                
                methods_data = response.json()
                if methods_data.get('success'):
                    print(f"  + 支持的方法: {', '.join(methods_data.get('methods', {}).keys())}")
                else:
                    print(f"  - 获取方法失败: {methods_data.get('error')}")
            else:
                print(f"  - 获取方法接口失败: HTTP {response.status_code}")
        else:
            print(f"  - 健康检查失败: HTTP {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"  - 测试失败: {e}")

def main():
    """主函数"""
    print("=== 说话人分离API服务启动器 ===")
    
    # 检查依赖
    if not check_dependencies():
        print("\n请先安装必要的依赖")
        return
    
    # 检查系统文件
    if not check_system_files():
        print("\n请确保所有系统文件都存在")
        return
    
    # 显示API信息
    show_api_info()
    
    # 启动服务
    process = start_api_service()
    
    if process:
        try:
            # 测试服务
            test_api_service()
            
            print(f"\n=== 服务运行中 ===")
            print("按 Ctrl+C 停止服务")
            
            # 等待用户中断
            process.wait()
            
        except KeyboardInterrupt:
            print(f"\n=== 停止服务 ===")
            process.terminate()
            process.wait()
            print("  + 服务已停止")
    else:
        print("\n服务启动失败")

if __name__ == "__main__":
    main()
