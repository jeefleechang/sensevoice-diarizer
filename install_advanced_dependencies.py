#!/usr/bin/env python3
"""
安装高级说话人分离系统依赖
"""

import subprocess
import sys
import os

def install_package(package):
    """安装Python包"""
    try:
        print(f"+ 安装 {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"  + {package} 安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  - {package} 安装失败: {e}")
        return False

def check_package(package):
    """检查包是否已安装"""
    try:
        __import__(package)
        return True
    except ImportError:
        return False

def main():
    """主安装函数"""
    print("=== 安装高级说话人分离系统依赖 ===")
    
    # 基础依赖
    basic_packages = [
        "torch>=1.13.0",
        "torchaudio>=0.13.0", 
        "librosa>=0.9.0",
        "soundfile>=0.10.0",
        "numpy>=1.21.0",
        "scipy>=1.7.0",
        "scikit-learn>=1.0.0"
    ]
    
    # ModelScope相关
    modelscope_packages = [
        "modelscope>=1.9.0",
        "funasr>=1.2.0"
    ]
    
    # 说话人分离相关
    diarization_packages = [
        "pyannote.audio>=3.0.0",
        "speechbrain>=0.5.0",
        "torch-audiomentations>=0.11.0"
    ]
    
    # Transformers相关
    transformers_packages = [
        "transformers>=4.21.0",
        "datasets>=2.0.0",
        "accelerate>=0.20.0"
    ]
    
    # 配置和工具
    config_packages = [
        "pyyaml>=6.0",
        "aiofiles>=0.8.0",
        "tqdm>=4.60.0",
        "flask>=2.0.0",
        "werkzeug>=2.0.0"
    ]
    
    all_packages = {
        "基础依赖": basic_packages,
        "ModelScope": modelscope_packages,
        "说话人分离": diarization_packages,
        "Transformers": transformers_packages,
        "配置工具": config_packages
    }
    
    success_count = 0
    total_count = 0
    
    for category, packages in all_packages.items():
        print(f"\n--- {category} ---")
        
        for package in packages:
            total_count += 1
            
            # 提取包名（去掉版本号）
            package_name = package.split(">=")[0].split("==")[0]
            
            # 检查是否已安装
            if check_package(package_name):
                print(f"  + {package} 已安装")
                success_count += 1
            else:
                if install_package(package):
                    success_count += 1
    
    print(f"\n=== 安装完成 ===")
    print(f"成功安装: {success_count}/{total_count}")
    
    if success_count == total_count:
        print("+ 所有依赖安装成功!")
    else:
        print("- 部分依赖安装失败，请手动安装")
    
    # 测试关键模块
    print(f"\n=== 测试关键模块 ===")
    
    test_modules = [
        ("torch", "PyTorch"),
        ("librosa", "Librosa"),
        ("soundfile", "SoundFile"),
        ("numpy", "NumPy"),
        ("yaml", "PyYAML")
    ]
    
    optional_modules = [
        ("modelscope", "ModelScope"),
        ("funasr", "FunASR"),
        ("pyannote.audio", "pyannote.audio"),
        ("speechbrain", "SpeechBrain"),
        ("transformers", "Transformers")
    ]
    
    print("必需模块:")
    for module, name in test_modules:
        if check_package(module):
            print(f"  + {name} 可用")
        else:
            print(f"  - {name} 不可用")
    
    print("\n可选模块:")
    for module, name in optional_modules:
        if check_package(module):
            print(f"  + {name} 可用")
        else:
            print(f"  - {name} 不可用")
    
    print(f"\n=== 安装说明 ===")
    print("1. 基础依赖必须安装成功才能运行系统")
    print("2. ModelScope用于CAM++和3D-Speaker模型")
    print("3. pyannote.audio用于pyannote说话人分离")
    print("4. 如果某些模块安装失败，系统会自动回退到基础方法")
    
    # 创建模型目录
    print(f"\n=== 创建模型目录 ===")
    model_dirs = [
        "models/vad",
        "models/diarization", 
        "models/sensevoice/large"
    ]
    
    for model_dir in model_dirs:
        try:
            os.makedirs(model_dir, exist_ok=True)
            print(f"  + 创建目录: {model_dir}")
        except Exception as e:
            print(f"  - 创建目录失败 {model_dir}: {e}")

if __name__ == "__main__":
    main()
