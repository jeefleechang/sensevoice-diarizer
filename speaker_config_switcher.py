#!/usr/bin/env python3
"""
配置文件切换工具 - 支持说话人识别启用/禁用
"""

import os
import yaml
from config_manager import get_config_manager

def create_speaker_enabled_config():
    """创建启用说话人识别的配置"""
    print("=== 创建启用说话人识别的配置 ===")
    
    config_manager = get_config_manager("config.yaml")
    
    # 启用说话人识别
    config_manager.set("speaker_diarization.enabled", True)
    config_manager.set("speaker_diarization.fallback_speaker", "UNKNOWN")
    
    # 恢复客服关键词
    customer_service_keywords = [
        "您好", "联通客服", "工号", "感谢您", "优惠", "会员", 
        "套餐", "办理", "请问", "先生", "女士", "这边", "我们", 
        "为您", "祝您", "打扰", "来电", "支持", "下月", "正常",
        "腾讯", "爱奇艺", "优质用户", "视频彩铃", "秒杀", "短信",
        "领取", "使用", "会员", "链接", "当月", "过期", "失效",
        "专属", "下个月", "月租", "优惠", "处理", "放心", "联系",
        "中国联通", "联通", "客服", "来电", "给您", "先生", "女士",
        "给您来电", "感谢您的支持", "下个月开始", "保持正常用",
        "每个月都可以领取", "任选两款", "优质用户", "收到短信",
        "别忘记", "学会员来用", "挺明白", "说实话", "给您看",
        "正常用的", "40多种", "热门会员", "月26元", "任选两款来用",
        "收到短信", "自己联系", "根据短信链接", "当月领", "未领回失效",
        "领取的权益", "页面显示为准", "每个月", "视频彩铃", "会员",
        "下个月就能用", "优质用户", "月租26元", "享受优惠", "记得关注短信",
        "及时的来领取使用", "尾号0526", "号码是您在用的", "现在打电话",
        "号码是您在使用的", "对不对", "有不懂的问题", "拨打96909",
        "联系我们", "再见"
    ]
    
    # 恢复客户关键词
    customer_keywords = [
        "多少钱", "月租", "好", "嗯", "行", "没有", "我", "我的", 
        "不办", "不他", "嗯嗯", "清楚", "问题", "女士", "通话", 
        "手机号码", "机主", "本人", "业务", "拨打", "服务电话", 
        "生活愉快", "再见", "对不对", "对对", "拜", "明白", "说实话",
        "好的", "嗯", "行", "明白", "清楚", "问题", "没有", "我",
        "我的", "不办", "不他", "嗯嗯", "女士", "通话", "手机号码",
        "机主", "本人", "业务", "拨打", "服务电话", "生活愉快",
        "再见", "对不对", "对对", "拜", "明白", "说实话", "好了"
    ]
    
    config_manager.set("speaker_diarization.customer_service_keywords", customer_service_keywords)
    config_manager.set("speaker_diarization.customer_keywords", customer_keywords)
    
    print("+ 已启用说话人识别功能")
    print("+ 已恢复客服和客户关键词")
    print(f"  客服关键词数量: {len(customer_service_keywords)}")
    print(f"  客户关键词数量: {len(customer_keywords)}")
    print(f"  默认说话人: {config_manager.get('speaker_diarization.fallback_speaker')}")

def create_speaker_disabled_config():
    """创建禁用说话人识别的配置"""
    print("=== 创建禁用说话人识别的配置 ===")
    
    config_manager = get_config_manager("config.yaml")
    
    # 禁用说话人识别
    config_manager.set("speaker_diarization.enabled", False)
    config_manager.set("speaker_diarization.fallback_speaker", "说话人")
    
    # 清空关键词
    config_manager.set("speaker_diarization.customer_service_keywords", [])
    config_manager.set("speaker_diarization.customer_keywords", [])
    
    print("+ 已禁用说话人识别功能")
    print("+ 已清空客服和客户关键词")
    print("+ 所有说话人将标记为 '说话人'")

def show_current_config():
    """显示当前配置状态"""
    print("=== 当前说话人识别配置 ===")
    
    config_manager = get_config_manager("config.yaml")
    
    enabled = config_manager.get("speaker_diarization.enabled")
    fallback = config_manager.get("speaker_diarization.fallback_speaker")
    customer_keywords = config_manager.get("speaker_diarization.customer_keywords", [])
    service_keywords = config_manager.get("speaker_diarization.customer_service_keywords", [])
    
    print(f"启用状态: {enabled}")
    print(f"默认说话人: {fallback}")
    print(f"客户关键词数量: {len(customer_keywords)}")
    print(f"客服关键词数量: {len(service_keywords)}")
    
    if enabled:
        print("当前模式: 区分角色模式 (客服/客户)")
        if customer_keywords:
            print(f"  客户关键词示例: {customer_keywords[:3]}...")
        if service_keywords:
            print(f"  客服关键词示例: {service_keywords[:3]}...")
    else:
        print("当前模式: 不区分角色模式 (统一标记)")

def test_both_modes():
    """测试两种模式的效果"""
    print("\n=== 测试两种模式效果 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    from transcription_service import SenseVoiceTranscriptionService
    
    # 测试1: 启用说话人识别
    print("\n1. 测试启用说话人识别模式:")
    create_speaker_enabled_config()
    
    service = SenseVoiceTranscriptionService(config_file="config.yaml")
    result = service.process_audio(test_audio, "test_speaker_enabled")
    
    if result and result.get("success"):
        speakers = list(result['statistics']['speakers'].keys())
        print(f"  说话人: {speakers}")
        print(f"  分段数: {result['statistics']['total_segments']}")
    
    # 测试2: 禁用说话人识别
    print("\n2. 测试禁用说话人识别模式:")
    create_speaker_disabled_config()
    
    service = SenseVoiceTranscriptionService(config_file="config.yaml")
    result = service.process_audio(test_audio, "test_speaker_disabled")
    
    if result and result.get("success"):
        speakers = list(result['statistics']['speakers'].keys())
        print(f"  说话人: {speakers}")
        print(f"  分段数: {result['statistics']['total_segments']}")

def main():
    """主函数"""
    print("SenseVoice说话人识别配置切换工具")
    print("=" * 50)
    
    # 显示当前配置
    show_current_config()
    
    # 提供快速切换选项
    print("\n快速切换选项:")
    print("1. 启用说话人识别 (区分客服/客户)")
    print("2. 禁用说话人识别 (统一标记为'说话人')")
    print("3. 测试两种模式")
    
    choice = input("\n请选择 (1-3): ").strip()
    
    if choice == "1":
        create_speaker_enabled_config()
        show_current_config()
    elif choice == "2":
        create_speaker_disabled_config()
        show_current_config()
    elif choice == "3":
        test_both_modes()
    else:
        print("无效选择")
    
    print("\n" + "=" * 50)
    print("配置说明:")
    print("• 启用说话人识别: 根据关键词区分'客服'和'客户'")
    print("• 禁用说话人识别: 所有说话人统一标记为'说话人'")
    print("• 配置文件会自动保存修改")
    print("• 可以通过此工具随时切换模式")

if __name__ == "__main__":
    main()