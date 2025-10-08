"""
配置文件管理系统
管理转写服务的各种配置参数
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = "config.yaml"):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = self._load_default_config()
        self._load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return {
            "model": {
                "path": "models/sensevoice/large",
                "device": "cpu",
                "trust_remote_code": True,
                "disable_update": True
            },
            "vad": {
                "model": "fsmn-vad",
                "max_single_segment_time": 30000
            },
            "transcription": {
                "language": "auto",
                "use_itn": True,
                "batch_size_s": 60,
                "merge_vad": True,
                "merge_length_s": 15,
                "timestamp_postprocess": True,
                "speaker_diarization": True,
                "emotion_recognition": True
            },
            "segmentation": {
                "enabled": True,
                "min_segment_length": 5,
                "max_segments": 50,
                "break_points": [
                    "。", "？", "！", "?", "!",
                    "嗯", "好", "行", "明白", "清楚",
                    "先生", "女士", "您好", "感谢您",
                    "拜", "再见", "好了"
                ],
                "fine_grained_breaks": [
                    "，", ",", "、", "；", ";",
                    "嗯", "啊", "哦", "好", "行", "明白",
                    "先生", "女士", "您好", "感谢", "拜", "再见"
                ],
                "min_fine_segment_length": 3,
                "enable_text_cleaning": True,
                "clean_patterns": [
                    r'<\|[^|]*\|>',  # SenseVoice特殊标记
                    r'\s+',          # 多余空格
                ]
            },
            "speaker_diarization": {
                "enabled": True,
                "method": "keyword_matching",  # keyword_matching, ml_based, hybrid
                "confidence_threshold": 0.6,
                "customer_service_keywords": [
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
                ],
                "customer_keywords": [
                    "多少钱", "月租", "好", "嗯", "行", "没有", "我", "我的", 
                    "不办", "不他", "嗯嗯", "清楚", "问题", "女士", "通话", 
                    "手机号码", "机主", "本人", "业务", "拨打", "服务电话", 
                    "生活愉快", "再见", "对不对", "对对", "拜", "明白", "说实话",
                    "好的", "嗯", "行", "明白", "清楚", "问题", "没有", "我",
                    "我的", "不办", "不他", "嗯嗯", "女士", "通话", "手机号码",
                    "机主", "本人", "业务", "拨打", "服务电话", "生活愉快",
                    "再见", "对不对", "对对", "拜", "明白", "说实话", "好了"
                ],
                "unknown_fallback": True,
                "fallback_speaker": "UNKNOWN"
            },
            "emotion_recognition": {
                "enabled": True,
                "method": "rule_based",  # rule_based, ml_based, hybrid
                "emotions": {
                    "友好": ["您好", "感谢", "祝您", "打扰", "先生", "女士"],
                    "同意": ["嗯", "好", "行", "明白", "清楚", "可以"],
                    "询问": ["多少钱", "月租", "问题", "请问", "对不对"],
                    "礼貌": ["再见", "拜", "好了", "谢谢"],
                    "解释": ["是这样的", "给您", "我们", "这边", "以后"],
                    "确认": ["是的", "对", "没错", "正确"],
                    "中性": []  # 默认情感
                },
                "default_emotion": "中性"
            },
            "volume_analysis": {
                "enabled": True,
                "reference_db": -60,
                "volume_levels": {
                    "很大": {"min": 80, "max": 100},
                    "较大": {"min": 60, "max": 80},
                    "中等": {"min": 40, "max": 60},
                    "较小": {"min": 20, "max": 40},
                    "很小": {"min": 0, "max": 20}
                },
                "volume_descriptions": {
                    "很大": "很大",
                    "较大": "较大", 
                    "中等": "中等",
                    "较小": "较小",
                    "很小": "很小",
                    "无音频": "无音频"
                },
                "include_detailed_stats": True,
                "detailed_stats": ["avg_volume_db", "max_volume_db", "min_volume_db", "volume_std"]
            },
            "output": {
                "default_dir": "transcription_results",
                "formats": ["json", "txt", "srt"],
                "include_volume": True,
                "include_emotion": True,
                "include_timestamps": True,
                "include_speaker": True,
                "json_indent": 2,
                "txt_separator": "----------------------------------------",
                "srt_include_tags": True
            },
            "api": {
                "host": "0.0.0.0",
                "port": 5000,
                "max_file_size": 100 * 1024 * 1024,  # 100MB
                "debug": False
            }
        }
    
    def _load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    if self.config_file.endswith('.yaml') or self.config_file.endswith('.yml'):
                        user_config = yaml.safe_load(f)
                    else:
                        user_config = json.load(f)
                
                # 合并配置
                self._merge_config(self.config, user_config)
                print(f"+ 配置文件加载成功: {self.config_file}")
            except Exception as e:
                print(f"- 配置文件加载失败: {e}")
                print("+ 使用默认配置")
        else:
            print(f"+ 配置文件不存在，使用默认配置")
            self._save_config()
    
    def _merge_config(self, default: Dict, user: Dict):
        """递归合并配置"""
        for key, value in user.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_config(default[key], value)
            else:
                default[key] = value
    
    def _save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                if self.config_file.endswith('.yaml') or self.config_file.endswith('.yml'):
                    yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
                else:
                    json.dump(self.config, f, ensure_ascii=False, indent=2)
            print(f"+ 配置文件已保存: {self.config_file}")
        except Exception as e:
            print(f"- 配置文件保存失败: {e}")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key_path: 配置键路径，如 "model.path"
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any):
        """
        设置配置值
        
        Args:
            key_path: 配置键路径，如 "model.path"
            value: 配置值
        """
        keys = key_path.split('.')
        config = self.config
        
        # 导航到目标位置
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # 设置值
        config[keys[-1]] = value
    
    def get_model_config(self) -> Dict[str, Any]:
        """获取模型配置"""
        return self.get("model", {})
    
    def get_vad_config(self) -> Dict[str, Any]:
        """获取VAD配置"""
        return self.get("vad", {})
    
    def get_transcription_config(self) -> Dict[str, Any]:
        """获取转写配置"""
        return self.get("transcription", {})
    
    def get_output_config(self) -> Dict[str, Any]:
        """获取输出配置"""
        return self.get("output", {})
    
    def get_api_config(self) -> Dict[str, Any]:
        """获取API配置"""
        return self.get("api", {})
    
    def get_volume_config(self) -> Dict[str, Any]:
        """获取音量配置"""
        return self.get("volume", {})
    
    def get_segmentation_config(self) -> Dict[str, Any]:
        """获取分段配置"""
        return self.get("segmentation", {})
    
    def get_speaker_diarization_config(self) -> Dict[str, Any]:
        """获取说话人识别配置"""
        return self.get("speaker_diarization", {})
    
    def get_emotion_recognition_config(self) -> Dict[str, Any]:
        """获取情感识别配置"""
        return self.get("emotion_recognition", {})
    
    def get_volume_analysis_config(self) -> Dict[str, Any]:
        """获取音量分析配置"""
        return self.get("volume_analysis", {})
    
    def is_feature_enabled(self, feature: str) -> bool:
        """
        检查功能是否启用
        
        Args:
            feature: 功能名称 (segmentation, speaker_diarization, emotion_recognition, volume_analysis)
            
        Returns:
            是否启用
        """
        return self.get(f"{feature}.enabled", True)
    
    def get_speaker_keywords(self) -> Dict[str, list]:
        """获取说话人关键词"""
        speaker_config = self.get_speaker_diarization_config()
        return {
            "customer_service_keywords": speaker_config.get("customer_service_keywords", []),
            "customer_keywords": speaker_config.get("customer_keywords", [])
        }
    
    def create_output_dir(self, base_dir: Optional[str] = None) -> str:
        """
        创建输出目录
        
        Args:
            base_dir: 基础目录，如果为None则使用配置中的默认目录
            
        Returns:
            创建的目录路径
        """
        if base_dir is None:
            base_dir = self.get("output.default_dir", "transcription_results")
        
        output_path = Path(base_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        return str(output_path)
    
    def validate_config(self) -> Dict[str, Any]:
        """
        验证配置
        
        Returns:
            验证结果
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # 检查模型路径
        model_path = self.get("model.path")
        if not os.path.exists(model_path):
            result["errors"].append(f"模型路径不存在: {model_path}")
            result["valid"] = False
        
        # 检查输出目录权限
        output_dir = self.get("output.default_dir")
        try:
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            result["errors"].append(f"无法创建输出目录: {output_dir}, 错误: {e}")
            result["valid"] = False
        
        # 检查API配置
        api_port = self.get("api.port")
        if not isinstance(api_port, int) or api_port < 1 or api_port > 65535:
            result["warnings"].append(f"API端口配置可能无效: {api_port}")
        
        return result
    
    def export_config(self, export_path: str):
        """
        导出配置到文件
        
        Args:
            export_path: 导出文件路径
        """
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                if export_path.endswith('.yaml') or export_path.endswith('.yml'):
                    yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
                else:
                    json.dump(self.config, f, ensure_ascii=False, indent=2)
            print(f"+ 配置已导出到: {export_path}")
        except Exception as e:
            print(f"- 配置导出失败: {e}")
    
    def import_config(self, import_path: str):
        """
        从文件导入配置
        
        Args:
            import_path: 导入文件路径
        """
        if not os.path.exists(import_path):
            print(f"- 导入文件不存在: {import_path}")
            return
        
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                if import_path.endswith('.yaml') or import_path.endswith('.yml'):
                    imported_config = yaml.safe_load(f)
                else:
                    imported_config = json.load(f)
            
            self._merge_config(self.config, imported_config)
            self._save_config()
            print(f"+ 配置已从 {import_path} 导入")
        except Exception as e:
            print(f"- 配置导入失败: {e}")


# 全局配置实例
config_manager = ConfigManager()


def get_config_manager(config_file: str = "config.yaml") -> ConfigManager:
    """获取配置管理器实例"""
    return ConfigManager(config_file)


if __name__ == "__main__":
    # 测试配置管理器
    print("=== 配置管理器测试 ===")
    
    # 创建配置管理器
    config = ConfigManager("test_config.yaml")
    
    # 测试获取配置
    print(f"模型路径: {config.get('model.path')}")
    print(f"API端口: {config.get('api.port')}")
    print(f"输出目录: {config.get('output.default_dir')}")
    
    # 测试设置配置
    config.set("api.port", 8080)
    print(f"修改后的API端口: {config.get('api.port')}")
    
    # 验证配置
    validation = config.validate_config()
    print(f"配置验证结果: {validation}")
    
    # 导出配置
    config.export_config("exported_config.json")
    
    print("配置管理器测试完成")
