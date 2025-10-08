#!/usr/bin/env python3
"""
说话人分离方法选择演示
展示如何选择和使用不同的说话人分离方法
"""

import os
import sys
from pathlib import Path

def show_methods_info():
    """显示方法信息"""
    print("=== 说话人分离方法选择指南 ===")
    print("\n支持的方法:")
    
    methods = {
        'advanced': {
            'name': '高级方法',
            'description': '使用CAM++/3D-Speaker等深度学习模型',
            'features': ['VAD检测', '深度学习分离', '高精度识别', '多说话人支持'],
            'pros': ['识别准确率高', '支持复杂场景', '多说话人支持'],
            'cons': ['处理速度较慢', '需要更多计算资源', '依赖模型文件'],
            'use_case': '需要高精度说话人分离的场景'
        },
        'keyword_matching': {
            'name': '关键词匹配',
            'description': '基于预定义关键词进行角色识别',
            'features': ['快速处理', '稳定可靠', '角色识别', '轻量级'],
            'pros': ['处理速度快', '资源消耗少', '稳定可靠', '易于理解'],
            'cons': ['依赖关键词', '可能无法识别新角色', '准确率有限'],
            'use_case': '客服对话、需要快速处理的场景'
        },
        'hybrid': {
            'name': '混合方法',
            'description': '优先使用高级方法，失败时自动回退',
            'features': ['智能选择', '自动回退', '最佳兼容性', '高成功率'],
            'pros': ['兼顾准确性和稳定性', '自动回退机制', '高成功率'],
            'cons': ['处理时间可能较长', '逻辑复杂'],
            'use_case': '需要最佳兼容性和稳定性的场景'
        }
    }
    
    for method_id, info in methods.items():
        print(f"\n{method_id.upper()}: {info['name']}")
        print(f"  描述: {info['description']}")
        print(f"  特点: {', '.join(info['features'])}")
        print(f"  优势: {', '.join(info['pros'])}")
        print(f"  劣势: {', '.join(info['cons'])}")
        print(f"  适用场景: {info['use_case']}")

def show_usage_examples():
    """显示使用示例"""
    print("\n=== 使用示例 ===")
    
    print("\n1. Web界面使用:")
    print("   python start_service.py")
    print("   选择 '2. Web界面'")
    print("   在浏览器中访问 http://localhost:5000")
    print("   选择音频文件和方法")
    print("   点击开始转写")
    
    print("\n2. API接口使用:")
    print("   python start_service.py")
    print("   选择 '1. API服务'")
    print("   使用以下代码调用API:")
    print("""
   import requests
   
   # 转写音频
   files = {'file': open('audio.mp3', 'rb')}
   data = {'method': 'advanced', 'output_format': 'all'}
   response = requests.post('http://localhost:5000/api/transcribe', files=files, data=data)
   result = response.json()
   """)
    
    print("\n3. Python客户端使用:")
    print("   from speaker_diarization_client import SpeakerDiarizationClient")
    print("   client = SpeakerDiarizationClient()")
    print("   result = client.transcribe_audio('audio.mp3', method='advanced')")
    
    print("\n4. 配置文件使用:")
    print("   编辑 config.yaml 文件:")
    print("   speaker_diarization:")
    print("     method: 'advanced'  # 或 'keyword_matching', 'hybrid'")

def show_method_selection_guide():
    """显示方法选择指南"""
    print("\n=== 方法选择指南 ===")
    
    print("\n根据需求选择方法:")
    
    print("\n1. 高精度需求:")
    print("   推荐: advanced")
    print("   场景: 学术研究、法律记录、医疗记录")
    print("   特点: 识别准确率最高，支持复杂场景")
    
    print("\n2. 快速处理需求:")
    print("   推荐: keyword_matching")
    print("   场景: 客服对话、实时处理、批量处理")
    print("   特点: 处理速度最快，资源消耗最少")
    
    print("\n3. 平衡需求:")
    print("   推荐: hybrid")
    print("   场景: 生产环境、不确定场景、高可靠性要求")
    print("   特点: 兼顾准确性和稳定性，自动回退")
    
    print("\n4. 资源限制:")
    print("   推荐: keyword_matching")
    print("   场景: 低配置设备、云端部署、成本控制")
    print("   特点: 资源消耗最少，部署简单")
    
    print("\n5. 未知场景:")
    print("   推荐: hybrid")
    print("   场景: 新项目、测试环境、多场景应用")
    print("   特点: 自动适应，最佳兼容性")

def show_performance_comparison():
    """显示性能对比"""
    print("\n=== 性能对比 ===")
    
    print("\n处理速度 (相对值):")
    print("  keyword_matching: 100% (最快)")
    print("  hybrid: 80-100% (取决于回退)")
    print("  advanced: 60-80% (较慢)")
    
    print("\n识别准确率:")
    print("  advanced: 90-95% (最高)")
    print("  hybrid: 85-95% (取决于回退)")
    print("  keyword_matching: 70-85% (中等)")
    
    print("\n资源消耗:")
    print("  keyword_matching: 低")
    print("  hybrid: 中等")
    print("  advanced: 高")
    
    print("\n稳定性:")
    print("  keyword_matching: 高")
    print("  hybrid: 最高")
    print("  advanced: 中等")

def show_configuration_examples():
    """显示配置示例"""
    print("\n=== 配置示例 ===")
    
    print("\n1. 高级方法配置:")
    print("""
   speaker_diarization:
     method: "advanced"
     advanced_config:
       diarization_method: "cam_plus"
       device: "cpu"
       vad_model_path: "models/vad"
       diarization_model_path: "models/diarization"
   """)
    
    print("\n2. 关键词匹配配置:")
    print("""
   speaker_diarization:
     method: "keyword_matching"
     confidence_threshold: 0.6
     customer_keywords: ["多少钱", "月租", "好", "嗯"]
     customer_service_keywords: ["您好", "联通客服", "工号"]
   """)
    
    print("\n3. 混合方法配置:")
    print("""
   speaker_diarization:
     method: "hybrid"
     advanced_config:
       diarization_method: "cam_plus"
       fallback_to_keywords: true
   """)

def show_troubleshooting():
    """显示故障排除"""
    print("\n=== 故障排除 ===")
    
    print("\n1. 方法不可用:")
    print("   检查: 模型文件是否存在")
    print("   解决: 重新安装依赖或使用其他方法")
    
    print("\n2. 处理失败:")
    print("   检查: 音频文件格式和大小")
    print("   解决: 使用支持的格式，控制文件大小")
    
    print("\n3. 识别准确率低:")
    print("   检查: 音频质量和说话人数量")
    print("   解决: 使用高级方法或改善音频质量")
    
    print("\n4. 处理速度慢:")
    print("   检查: 设备配置和方法选择")
    print("   解决: 使用关键词匹配方法或升级设备")

def main():
    """主函数"""
    print("=== 说话人分离方法选择指南 ===")
    
    # 显示方法信息
    show_methods_info()
    
    # 显示使用示例
    show_usage_examples()
    
    # 显示方法选择指南
    show_method_selection_guide()
    
    # 显示性能对比
    show_performance_comparison()
    
    # 显示配置示例
    show_configuration_examples()
    
    # 显示故障排除
    show_troubleshooting()
    
    print("\n=== 总结 ===")
    print("选择说话人分离方法时，请考虑:")
    print("1. 精度要求 - 高精度选择advanced")
    print("2. 速度要求 - 快速处理选择keyword_matching")
    print("3. 稳定性要求 - 平衡需求选择hybrid")
    print("4. 资源限制 - 低配置选择keyword_matching")
    print("5. 未知场景 - 不确定时选择hybrid")
    
    print("\n推荐使用流程:")
    print("1. 先尝试keyword_matching方法")
    print("2. 如果精度不够，尝试advanced方法")
    print("3. 如果需要平衡，使用hybrid方法")
    print("4. 根据实际效果调整配置")

if __name__ == "__main__":
    main()
