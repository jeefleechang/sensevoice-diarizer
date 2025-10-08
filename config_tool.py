#!/usr/bin/env python3
"""
SenseVoice配置管理工具
用于创建、修改和验证配置文件
"""

import os
import sys
import argparse
import yaml
from pathlib import Path
from config_manager import get_config_manager

def create_config_file(config_file: str = "config.yaml"):
    """创建配置文件"""
    print(f"创建配置文件: {config_file}")
    
    config_manager = get_config_manager(config_file)
    
    # 保存默认配置
    config_manager._save_config()
    
    print(f"+ 配置文件已创建: {config_file}")
    print("+ 包含以下配置项:")
    print("  - 模型配置")
    print("  - 分段配置")
    print("  - 说话人识别配置")
    print("  - 情感识别配置")
    print("  - 音量分析配置")
    print("  - 输出配置")
    print("  - API配置")

def show_config(config_file: str = "config.yaml"):
    """显示当前配置"""
    print(f"显示配置文件: {config_file}")
    
    if not os.path.exists(config_file):
        print(f"- 配置文件不存在: {config_file}")
        print("+ 使用 --create 参数创建配置文件")
        return
    
    config_manager = get_config_manager(config_file)
    config = config_manager.config
    
    print("\n=== 当前配置 ===")
    print(yaml.dump(config, allow_unicode=True, indent=2))

def validate_config(config_file: str = "config.yaml"):
    """验证配置文件"""
    print(f"验证配置文件: {config_file}")
    
    if not os.path.exists(config_file):
        print(f"- 配置文件不存在: {config_file}")
        return False
    
    try:
        config_manager = get_config_manager(config_file)
        validation_results = config_manager.validate_config()
        
        print("\n=== 配置验证结果 ===")
        all_valid = True
        
        for key, valid in validation_results.items():
            status = "+ 通过" if valid else "- 失败"
            print(f"{key}: {status}")
            if not valid:
                all_valid = False
        
        if all_valid:
            print("\n+ 所有配置验证通过!")
        else:
            print("\n- 部分配置验证失败，请检查相关设置")
        
        return all_valid
        
    except Exception as e:
        print(f"- 配置文件验证失败: {e}")
        return False

def modify_config(config_file: str = "config.yaml"):
    """交互式修改配置"""
    print(f"交互式修改配置: {config_file}")
    
    if not os.path.exists(config_file):
        print(f"- 配置文件不存在: {config_file}")
        print("+ 使用 --create 参数创建配置文件")
        return
    
    config_manager = get_config_manager(config_file)
    
    print("\n=== 可修改的配置项 ===")
    print("1. 分段配置")
    print("2. 说话人识别配置")
    print("3. 情感识别配置")
    print("4. 音量分析配置")
    print("5. 输出配置")
    print("6. API配置")
    print("0. 退出")
    
    while True:
        try:
            choice = input("\n请选择要修改的配置项 (0-6): ").strip()
            
            if choice == "0":
                print("退出配置修改")
                break
            elif choice == "1":
                modify_segmentation_config(config_manager)
            elif choice == "2":
                modify_speaker_config(config_manager)
            elif choice == "3":
                modify_emotion_config(config_manager)
            elif choice == "4":
                modify_volume_config(config_manager)
            elif choice == "5":
                modify_output_config(config_manager)
            elif choice == "6":
                modify_api_config(config_manager)
            else:
                print("- 无效选择，请重新输入")
                
        except KeyboardInterrupt:
            print("\n退出配置修改")
            break
        except Exception as e:
            print(f"- 修改配置时出错: {e}")

def modify_segmentation_config(config_manager):
    """修改分段配置"""
    print("\n=== 分段配置 ===")
    
    # 启用/禁用分段
    enabled = config_manager.get("segmentation.enabled", True)
    new_enabled = input(f"启用分段功能 (当前: {enabled}) [y/n]: ").strip().lower()
    if new_enabled in ['y', 'yes', '是']:
        config_manager.set("segmentation.enabled", True)
    elif new_enabled in ['n', 'no', '否']:
        config_manager.set("segmentation.enabled", False)
    
    # 最小分段长度
    min_length = config_manager.get("segmentation.min_segment_length", 5)
    new_min_length = input(f"最小分段长度 (当前: {min_length}): ").strip()
    if new_min_length.isdigit():
        config_manager.set("segmentation.min_segment_length", int(new_min_length))
    
    print("+ 分段配置已更新")

def modify_speaker_config(config_manager):
    """修改说话人识别配置"""
    print("\n=== 说话人识别配置 ===")
    
    # 启用/禁用说话人识别
    enabled = config_manager.get("speaker_diarization.enabled", True)
    new_enabled = input(f"启用说话人识别 (当前: {enabled}) [y/n]: ").strip().lower()
    if new_enabled in ['y', 'yes', '是']:
        config_manager.set("speaker_diarization.enabled", True)
    elif new_enabled in ['n', 'no', '否']:
        config_manager.set("speaker_diarization.enabled", False)
    
    # 置信度阈值
    threshold = config_manager.get("speaker_diarization.confidence_threshold", 0.6)
    new_threshold = input(f"置信度阈值 (当前: {threshold}): ").strip()
    try:
        if new_threshold:
            config_manager.set("speaker_diarization.confidence_threshold", float(new_threshold))
    except ValueError:
        print("- 无效的阈值，保持原值")
    
    print("+ 说话人识别配置已更新")

def modify_emotion_config(config_manager):
    """修改情感识别配置"""
    print("\n=== 情感识别配置 ===")
    
    # 启用/禁用情感识别
    enabled = config_manager.get("emotion_recognition.enabled", True)
    new_enabled = input(f"启用情感识别 (当前: {enabled}) [y/n]: ").strip().lower()
    if new_enabled in ['y', 'yes', '是']:
        config_manager.set("emotion_recognition.enabled", True)
    elif new_enabled in ['n', 'no', '否']:
        config_manager.set("emotion_recognition.enabled", False)
    
    print("+ 情感识别配置已更新")

def modify_volume_config(config_manager):
    """修改音量分析配置"""
    print("\n=== 音量分析配置 ===")
    
    # 启用/禁用音量分析
    enabled = config_manager.get("volume_analysis.enabled", True)
    new_enabled = input(f"启用音量分析 (当前: {enabled}) [y/n]: ").strip().lower()
    if new_enabled in ['y', 'yes', '是']:
        config_manager.set("volume_analysis.enabled", True)
    elif new_enabled in ['n', 'no', '否']:
        config_manager.set("volume_analysis.enabled", False)
    
    # 参考音量
    reference_db = config_manager.get("volume_analysis.reference_db", -60)
    new_reference = input(f"参考音量dB (当前: {reference_db}): ").strip()
    try:
        if new_reference:
            config_manager.set("volume_analysis.reference_db", int(new_reference))
    except ValueError:
        print("- 无效的参考音量，保持原值")
    
    print("+ 音量分析配置已更新")

def modify_output_config(config_manager):
    """修改输出配置"""
    print("\n=== 输出配置 ===")
    
    # 输出目录
    output_dir = config_manager.get("output.default_dir", "transcription_results")
    new_output_dir = input(f"输出目录 (当前: {output_dir}): ").strip()
    if new_output_dir:
        config_manager.set("output.default_dir", new_output_dir)
    
    # 输出格式
    formats = config_manager.get("output.formats", ["json", "txt", "srt"])
    print(f"当前输出格式: {formats}")
    print("可选格式: json, txt, srt")
    new_formats = input("输入新格式 (用逗号分隔): ").strip()
    if new_formats:
        format_list = [f.strip() for f in new_formats.split(",")]
        config_manager.set("output.formats", format_list)
    
    print("+ 输出配置已更新")

def modify_api_config(config_manager):
    """修改API配置"""
    print("\n=== API配置 ===")
    
    # API端口
    port = config_manager.get("api.port", 5000)
    new_port = input(f"API端口 (当前: {port}): ").strip()
    try:
        if new_port:
            config_manager.set("api.port", int(new_port))
    except ValueError:
        print("- 无效的端口号，保持原值")
    
    # 调试模式
    debug = config_manager.get("api.debug", False)
    new_debug = input(f"调试模式 (当前: {debug}) [y/n]: ").strip().lower()
    if new_debug in ['y', 'yes', '是']:
        config_manager.set("api.debug", True)
    elif new_debug in ['n', 'no', '否']:
        config_manager.set("api.debug", False)
    
    print("+ API配置已更新")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="SenseVoice配置管理工具")
    parser.add_argument("--config", "-c", default="config.yaml", help="配置文件路径")
    parser.add_argument("--create", action="store_true", help="创建配置文件")
    parser.add_argument("--show", action="store_true", help="显示当前配置")
    parser.add_argument("--validate", action="store_true", help="验证配置文件")
    parser.add_argument("--modify", action="store_true", help="交互式修改配置")
    
    args = parser.parse_args()
    
    if args.create:
        create_config_file(args.config)
    elif args.show:
        show_config(args.config)
    elif args.validate:
        validate_config(args.config)
    elif args.modify:
        modify_config(args.config)
    else:
        print("SenseVoice配置管理工具")
        print("使用 --help 查看可用选项")
        print("\n常用命令:")
        print("  python config_tool.py --create    # 创建配置文件")
        print("  python config_tool.py --show      # 显示当前配置")
        print("  python config_tool.py --validate  # 验证配置文件")
        print("  python config_tool.py --modify    # 交互式修改配置")

if __name__ == "__main__":
    main()
