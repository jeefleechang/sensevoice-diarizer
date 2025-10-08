"""
SenseVoice音频转写系统 - 最终版本
使用最新的验证格式进行录音转写
"""

import os
import json
import librosa
import numpy as np
from datetime import datetime
from pathlib import Path

def verify_audio_file(audio_file_path):
    """验证音频文件"""
    print("=== 音频文件验证 ===")
    
    if not os.path.exists(audio_file_path):
        print(f"- 音频文件不存在: {audio_file_path}")
        return False
    
    try:
        # 获取文件信息
        file_size = os.path.getsize(audio_file_path) / (1024 * 1024)  # MB
        print(f"+ 文件路径: {audio_file_path}")
        print(f"+ 文件大小: {file_size:.1f} MB")
        
        # 加载音频文件
        y, sr = librosa.load(audio_file_path, sr=None)
        duration = len(y) / sr
        
        print(f"+ 采样率: {sr} Hz")
        print(f"+ 音频时长: {duration:.2f} 秒")
        print(f"+ 音频长度: {len(y)} 样本")
        
        # 基本音频分析
        rms = librosa.feature.rms(y=y)[0]
        db = librosa.amplitude_to_db(rms)
        
        print(f"+ 音频质量:")
        print(f"  - 平均音量: {np.mean(db):.2f} dB")
        print(f"  - 最大音量: {np.max(db):.2f} dB")
        print(f"  - 最小音量: {np.min(db):.2f} dB")
        print(f"  - 音量标准差: {np.std(db):.2f} dB")
        
        return True, y, sr, duration
        
    except Exception as e:
        print(f"- 音频文件验证失败: {e}")
        return False, None, None, None

def transcribe_audio(audio_file_path):
    """使用SenseVoice进行音频转写"""
    print("\\n=== SenseVoice音频转写 ===")
    
    try:
        from funasr import AutoModel
        
        model_path = "models/sensevoice/large"
        print(f"+ 加载模型: {model_path}")
        
        model = AutoModel(
            model=model_path,
            vad_model="fsmn-vad",
            vad_kwargs={"max_single_segment_time": 30000},
            device="cpu",
            trust_remote_code=True,
            disable_update=True
        )
        
        print("+ 模型加载成功")
        
        print("+ 正在处理音频...")
        result = model.generate(
            input=audio_file_path,
            cache={},
            language="auto",
            use_itn=True,
            batch_size_s=60,
            merge_vad=True,
            merge_length_s=15,
            hotword="",
            hotword_file="",
            timestamp_postprocess=True,
            speaker_diarization=True,
            emotion_recognition=True,
        )
        
        print("+ 音频处理完成")
        
        if result and result[0] and "text" in result[0]:
            print(f"+ 转写成功，获取到 {len(result)} 个分段")
            return result
        else:
            print("- 未获取到转写结果")
            return None
            
    except Exception as e:
        print(f"- 转写失败: {e}")
        return None

def analyze_volume_segments(audio_file_path, segments, y, sr):
    """分析每个分段的音量"""
    print("\\n=== 分段音量分析 ===")
    
    try:
        enhanced_segments = []
        
        for i, segment in enumerate(segments):
            # 获取时间信息
            start_time = segment.get('timestamp', {}).get('start', 0) / 1000  # 转换为秒
            end_time = segment.get('timestamp', {}).get('end', 0) / 1000
            
            if start_time == 0 and end_time == 0:
                # 如果没有时间戳，使用估算时间
                start_time = i * 5  # 假设每段5秒
                end_time = (i + 1) * 5
            
            # 转换为样本索引
            start_sample = int(start_time * sr)
            end_sample = int(end_time * sr)
            
            start_sample = max(0, start_sample)
            end_sample = min(len(y), end_sample)
            
            # 提取分段音频
            segment_audio = y[start_sample:end_sample]
            
            if len(segment_audio) > 0:
                # 计算音量指标
                rms = librosa.feature.rms(y=segment_audio)[0]
                db = librosa.amplitude_to_db(rms)
                
                avg_volume_db = float(np.mean(db))
                max_volume_db = float(np.max(db))
                min_volume_db = float(np.min(db))
                volume_std = float(np.std(db))
                
                # 计算音量等级 (0-100)
                volume_level = float(max(0, min(100, (avg_volume_db + 60) * 100 / 60)))
                
                # 音量描述
                if volume_level > 80:
                    volume_desc = "很大"
                elif volume_level > 60:
                    volume_desc = "较大"
                elif volume_level > 40:
                    volume_desc = "中等"
                elif volume_level > 20:
                    volume_desc = "较小"
                else:
                    volume_desc = "很小"
                
                enhanced_segment = {
                    'segment_id': i + 1,
                    'text': segment.get('text', ''),
                    'start_time': start_time,
                    'end_time': end_time,
                    'speaker': segment.get('spk', 'UNKNOWN'),
                    'emotion': segment.get('emotion', 'UNKNOWN'),
                    'volume_info': {
                        'avg_volume_db': round(avg_volume_db, 2),
                        'max_volume_db': round(max_volume_db, 2),
                        'min_volume_db': round(min_volume_db, 2),
                        'volume_std': round(volume_std, 2),
                        'volume_level': round(volume_level, 1),
                        'volume_description': volume_desc
                    }
                }
                
                enhanced_segments.append(enhanced_segment)
                
                print(f"分段 {i+1}:")
                print(f"  时间: {start_time:.1f}s - {end_time:.1f}s")
                print(f"  说话人: {enhanced_segment['speaker']}")
                print(f"  情感: {enhanced_segment['emotion']}")
                print(f"  音量: {volume_level:.1f}% ({volume_desc})")
                print(f"  内容: {segment.get('text', '')[:50]}...")
                print()
        
        return enhanced_segments
        
    except Exception as e:
        print(f"- 音量分析失败: {e}")
        return segments

def save_results(audio_file_path, enhanced_segments):
    """保存转写结果"""
    print("\\n=== 保存转写结果 ===")
    
    output_dir = Path("transcription_results")
    output_dir.mkdir(exist_ok=True)
    
    base_name = Path(audio_file_path).stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 保存JSON格式
    json_file = output_dir / f"{base_name}_final_{timestamp}.json"
    
    result_data = {
        "audio_file": audio_file_path,
        "processing_time": datetime.now().isoformat(),
        "method": "SenseVoice + 音量分析",
        "total_segments": len(enhanced_segments),
        "segments": enhanced_segments,
        "speakers": {},
        "emotions": {},
        "volume_statistics": {}
    }
    
    # 统计说话人和情感
    speakers = {}
    emotions = {}
    volume_levels = []
    
    for segment in enhanced_segments:
        speaker = segment.get('speaker', 'UNKNOWN')
        emotion = segment.get('emotion', 'UNKNOWN')
        
        speakers[speaker] = speakers.get(speaker, 0) + 1
        emotions[emotion] = emotions.get(emotion, 0) + 1
        
        if 'volume_info' in segment:
            volume_levels.append(segment['volume_info']['volume_level'])
    
    result_data['speakers'] = speakers
    result_data['emotions'] = emotions
    
    if volume_levels:
        result_data['volume_statistics'] = {
            'avg_volume_level': round(np.mean(volume_levels), 1),
            'min_volume_level': round(min(volume_levels), 1),
            'max_volume_level': round(max(volume_levels), 1)
        }
    
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)
    
    print(f"+ JSON文件已保存: {json_file}")
    
    # 保存TXT格式
    txt_file = output_dir / f"{base_name}_final_{timestamp}.txt"
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write(f"音频文件: {audio_file_path}\\n")
        f.write(f"处理时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
        f.write(f"方法: SenseVoice + 音量分析\\n")
        f.write(f"总分段数: {len(enhanced_segments)}\\n")
        f.write("=" * 60 + "\\n\\n")
        
        for segment in enhanced_segments:
            f.write(f"【分段 {segment['segment_id']}】\\n")
            f.write(f"说话人: {segment['speaker']}\\n")
            f.write(f"时间: {segment['start_time']:.1f}s - {segment['end_time']:.1f}s\\n")
            f.write(f"情感: {segment['emotion']}\\n")
            
            if 'volume_info' in segment:
                vol_info = segment['volume_info']
                f.write(f"音量: {vol_info['volume_level']:.1f}% ({vol_info['volume_description']})\\n")
                f.write(f"音量详情: {vol_info['avg_volume_db']:.2f} dB\\n")
            
            f.write(f"内容: {segment['text']}\\n")
            f.write("\\n" + "-" * 40 + "\\n\\n")
    
    print(f"+ TXT文件已保存: {txt_file}")
    
    # 保存SRT格式
    srt_file = output_dir / f"{base_name}_final_{timestamp}.srt"
    with open(srt_file, 'w', encoding='utf-8') as f:
        for i, segment in enumerate(enhanced_segments):
            f.write(f"{i+1}\\n")
            
            start_time = segment['start_time']
            end_time = segment['end_time']
            
            start_str = f"{int(start_time//3600):02d}:{int((start_time%3600)//60):02d}:{int(start_time%60):02d},{int((start_time%1)*1000):03d}"
            end_str = f"{int(end_time//3600):02d}:{int((end_time%3600)//60):02d}:{int(end_time%60):02d},{int((end_time%1)*1000):03d}"
            
            f.write(f"{start_str} --> {end_str}\\n")
            
            # 包含音量信息
            if 'volume_info' in segment:
                vol_info = segment['volume_info']
                f.write(f"[{segment['speaker']}] ({segment['emotion']}) [音量:{vol_info['volume_level']:.1f}%] {segment['text']}\\n\\n")
            else:
                f.write(f"[{segment['speaker']}] ({segment['emotion']}) {segment['text']}\\n\\n")
    
    print(f"+ SRT文件已保存: {srt_file}")
    
    return True

def main():
    """主函数"""
    print("SenseVoice音频转写系统 - 最终版本")
    print("=" * 50)
    
    # 要验证的音频文件
    audio_file = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.158_5090-18841572853-20230730144139.mp3"
    
    # 1. 验证音频文件
    success, y, sr, duration = verify_audio_file(audio_file)
    if not success:
        return
    
    # 2. 进行音频转写
    result = transcribe_audio(audio_file)
    if not result:
        return
    
    # 3. 分析音量
    enhanced_segments = analyze_volume_segments(audio_file, result, y, sr)
    
    # 4. 保存结果
    success = save_results(audio_file, enhanced_segments)
    
    if success:
        print("\\n+ 音频验证和转写完成!")
        print("\\n=== 结果总结 ===")
        print(f"+ 总分段数: {len(enhanced_segments)}")
        print(f"+ 说话人: {list(set([s.get('speaker', 'UNKNOWN') for s in enhanced_segments]))}")
        print(f"+ 情感类型: {list(set([s.get('emotion', 'UNKNOWN') for s in enhanced_segments]))}")
        
        if enhanced_segments and 'volume_info' in enhanced_segments[0]:
            avg_volume = np.mean([s['volume_info']['volume_level'] for s in enhanced_segments])
            print(f"+ 平均音量: {avg_volume:.1f}%")
        
        print("\\n=== 文件位置 ===")
        print("+ 转写结果保存在: transcription_results/ 目录")
        print("+ 包含JSON、TXT和SRT三种格式")
        print("+ 使用最新的验证格式")
    else:
        print("\\n- 保存结果失败")

if __name__ == "__main__":
    main()

