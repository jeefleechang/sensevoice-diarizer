"""
简单测试脚本 - 验证对外调用接口
"""

import os
import sys
from pathlib import Path

def test_service_import():
    """测试服务导入"""
    print("=== 测试服务导入 ===")
    
    try:
        from transcription_service import SenseVoiceTranscriptionService
        print("+ SenseVoiceTranscriptionService 导入成功")
        
        # 测试服务初始化（不加载模型）
        print("+ 测试服务类结构...")
        service_class = SenseVoiceTranscriptionService
        methods = [method for method in dir(service_class) if not method.startswith('_')]
        print(f"+ 可用方法: {len(methods)} 个")
        
        return True
    except Exception as e:
        print(f"- 服务导入失败: {e}")
        return False

def test_config_manager():
    """测试配置管理器"""
    print("\n=== 测试配置管理器 ===")
    
    try:
        from config_manager import get_config_manager
        print("+ 配置管理器导入成功")
        
        config = get_config_manager()
        print("+ 配置管理器实例化成功")
        
        # 测试配置获取
        model_path = config.get("model.path")
        api_port = config.get("api.port")
        print(f"+ 模型路径: {model_path}")
        print(f"+ API端口: {api_port}")
        
        # 测试配置验证
        validation = config.validate_config()
        print(f"+ 配置验证: {'通过' if validation['valid'] else '失败'}")
        if validation['errors']:
            print(f"  错误: {validation['errors']}")
        if validation['warnings']:
            print(f"  警告: {validation['warnings']}")
        
        return True
    except Exception as e:
        print(f"- 配置管理器测试失败: {e}")
        return False

def test_api_client():
    """测试API客户端"""
    print("\n=== 测试API客户端 ===")
    
    try:
        # 检查API客户端文件是否存在
        if os.path.exists("api_client_example.py"):
            print("+ API客户端文件存在")
            
            # 尝试导入
            import api_client_example
            print("+ API客户端导入成功")
            
            # 测试客户端类
            client_class = api_client_example.SenseVoiceAPIClient
            print("+ API客户端类可用")
            
            return True
        else:
            print("- API客户端文件不存在")
            return False
    except Exception as e:
        print(f"- API客户端测试失败: {e}")
        return False

def test_file_structure():
    """测试文件结构"""
    print("\n=== 测试文件结构 ===")
    
    required_files = [
        "transcription_service.py",
        "api_server.py", 
        "config_manager.py",
        "requirements.txt",
        "README.md"
    ]
    
    optional_files = [
        "api_client_example.py",
        "usage_examples.py",
        "true_speaker_separation.py",
        "verify_audio.py"
    ]
    
    print("必需文件:")
    for file in required_files:
        if os.path.exists(file):
            print(f"+ {file}")
        else:
            print(f"- {file} (缺失)")
    
    print("\n可选文件:")
    for file in optional_files:
        if os.path.exists(file):
            print(f"+ {file}")
        else:
            print(f"- {file} (缺失)")
    
    # 检查目录
    directories = ["models", "transcription_results"]
    print("\n目录:")
    for dir_name in directories:
        if os.path.exists(dir_name):
            print(f"+ {dir_name}/")
        else:
            print(f"- {dir_name}/ (缺失)")

def test_command_line_interface():
    """测试命令行接口"""
    print("\n=== 测试命令行接口 ===")
    
    try:
        # 测试帮助信息
        import subprocess
        result = subprocess.run([
            sys.executable, "transcription_service.py", "--help"
        ], capture_output=True, text=True, encoding='gbk')
        
        if result.returncode == 0:
            print("+ 命令行接口帮助信息正常")
            print("+ 参数解析功能正常")
            return True
        else:
            print(f"- 命令行接口测试失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"- 命令行接口测试异常: {e}")
        return False

def main():
    """主函数"""
    print("SenseVoice音频转写服务 - 对外调用接口测试")
    print("=" * 60)
    
    tests = [
        ("服务导入", test_service_import),
        ("配置管理器", test_config_manager),
        ("API客户端", test_api_client),
        ("文件结构", test_file_structure),
        ("命令行接口", test_command_line_interface)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"- {test_name} 测试异常: {e}")
            results.append((test_name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "+ 通过" if result else "- 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总体结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("+ 所有测试通过！对外调用接口已就绪")
    else:
        print("- 部分测试失败，请检查相关组件")
    
    print("\n=== 使用说明 ===")
    print("1. 命令行接口:")
    print("   python transcription_service.py <音频文件> -o <输出目录>")
    print()
    print("2. API服务:")
    print("   python api_server.py")
    print("   然后访问 http://localhost:5000")
    print()
    print("3. 配置管理:")
    print("   python config_manager.py")
    print()
    print("4. API客户端:")
    print("   python api_client_example.py")

if __name__ == "__main__":
    main()
