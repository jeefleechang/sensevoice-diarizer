#!/usr/bin/env python3
"""
说话人分离服务API
提供REST API接口，支持多种说话人分离方法选择
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
import tempfile
import shutil

from hybrid_transcription_service import HybridTranscriptionService
from config_manager import get_config_manager

app = Flask(__name__)

# 配置
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'api_outputs'

# 支持的文件格式
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'm4a', 'flac', 'aac', 'ogg'}

# 支持的说话人分离方法
SUPPORTED_METHODS = {
    'advanced': {
        'name': '高级方法',
        'description': '使用CAM++/3D-Speaker等深度学习模型进行说话人分离',
        'features': ['VAD检测', '深度学习分离', '高精度识别', '多说话人支持']
    },
    'keyword_matching': {
        'name': '关键词匹配',
        'description': '基于预定义关键词进行客服和客户角色识别',
        'features': ['快速处理', '稳定可靠', '角色识别', '轻量级']
    },
    'hybrid': {
        'name': '混合方法',
        'description': '优先使用高级方法，失败时自动回退到关键词匹配',
        'features': ['智能选择', '自动回退', '最佳兼容性', '高成功率']
    }
}

def allowed_file(filename):
    """检查文件格式是否支持"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def create_directories():
    """创建必要的目录"""
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'supported_methods': list(SUPPORTED_METHODS.keys())
    })

@app.route('/api/methods', methods=['GET'])
def get_supported_methods():
    """获取支持的说话人分离方法"""
    return jsonify({
        'success': True,
        'methods': SUPPORTED_METHODS,
        'default_method': 'keyword_matching'
    })

@app.route('/api/methods/<method_name>', methods=['GET'])
def get_method_details(method_name):
    """获取特定方法的详细信息"""
    if method_name not in SUPPORTED_METHODS:
        return jsonify({
            'success': False,
            'error': f'不支持的方法: {method_name}',
            'supported_methods': list(SUPPORTED_METHODS.keys())
        }), 400
    
    return jsonify({
        'success': True,
        'method': method_name,
        'details': SUPPORTED_METHODS[method_name]
    })

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    """
    音频转写接口
    
    请求参数:
    - file: 音频文件
    - method: 说话人分离方法 (advanced/keyword_matching/hybrid)
    - output_format: 输出格式 (json/txt/srt/all)
    - include_volume: 是否包含音量分析 (true/false)
    - include_emotion: 是否包含情感分析 (true/false)
    """
    try:
        # 检查文件
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': '未提供音频文件'
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '未选择文件'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'不支持的文件格式。支持的格式: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # 获取参数
        method = request.form.get('method', 'keyword_matching')
        output_format = request.form.get('output_format', 'json')
        include_volume = request.form.get('include_volume', 'true').lower() == 'true'
        include_emotion = request.form.get('include_emotion', 'true').lower() == 'true'
        
        # 验证方法
        if method not in SUPPORTED_METHODS:
            return jsonify({
                'success': False,
                'error': f'不支持的说话人分离方法: {method}',
                'supported_methods': list(SUPPORTED_METHODS.keys())
            }), 400
        
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 保存上传的文件
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{task_id}_{filename}")
        file.save(file_path)
        
        # 创建输出目录
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], task_id)
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建转写服务
        service = HybridTranscriptionService()
        
        # 切换说话人分离方法
        service.switch_diarization_method(method)
        
        # 处理音频
        result = service.process_audio(file_path, output_dir)
        
        if not result.get('success'):
            return jsonify({
                'success': False,
                'error': result.get('message', '转写失败'),
                'task_id': task_id
            }), 500
        
        # 准备响应数据
        response_data = {
            'success': True,
            'task_id': task_id,
            'method': method,
            'method_name': SUPPORTED_METHODS[method]['name'],
            'processing_time': result.get('processing_time'),
            'total_segments': result.get('total_segments', 0),
            'audio_duration': result.get('statistics', {}).get('audio_duration', 0),
            'speakers': list(result.get('statistics', {}).get('speakers', {}).keys()),
            'emotions': result.get('statistics', {}).get('emotions', []),
            'avg_volume': result.get('statistics', {}).get('avg_volume', 0),
            'files': {}
        }
        
        # 根据输出格式返回文件
        if output_format in ['json', 'all']:
            json_file = f"{task_id}_result.json"
            json_path = os.path.join(output_dir, json_file)
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            response_data['files']['json'] = f"/api/download/{task_id}/json"
        
        if output_format in ['txt', 'all']:
            txt_file = f"{task_id}_result.txt"
            txt_path = os.path.join(output_dir, txt_file)
            service._save_txt_format(result, txt_path)
            response_data['files']['txt'] = f"/api/download/{task_id}/txt"
        
        if output_format in ['srt', 'all']:
            srt_file = f"{task_id}_result.srt"
            srt_path = os.path.join(output_dir, srt_file)
            service._save_srt_format(result, srt_path)
            response_data['files']['srt'] = f"/api/download/{task_id}/srt"
        
        # 清理上传的文件
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'处理异常: {str(e)}'
        }), 500

@app.route('/api/download/<task_id>/<format_type>', methods=['GET'])
def download_result(task_id, format_type):
    """下载转写结果文件"""
    try:
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], task_id)
        
        if not os.path.exists(output_dir):
            return jsonify({
                'success': False,
                'error': '任务不存在或已过期'
            }), 404
        
        # 查找文件
        files = os.listdir(output_dir)
        target_file = None
        
        for file in files:
            if file.endswith(f'.{format_type}'):
                target_file = file
                break
        
        if not target_file:
            return jsonify({
                'success': False,
                'error': f'未找到{format_type}格式的文件'
            }), 404
        
        file_path = os.path.join(output_dir, target_file)
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=f"{task_id}_result.{format_type}",
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'下载失败: {str(e)}'
        }), 500

@app.route('/api/task/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """获取任务状态"""
    try:
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], task_id)
        
        if not os.path.exists(output_dir):
            return jsonify({
                'success': False,
                'error': '任务不存在或已过期'
            }), 404
        
        # 查找结果文件
        files = os.listdir(output_dir)
        json_file = None
        
        for file in files:
            if file.endswith('.json'):
                json_file = file
                break
        
        if not json_file:
            return jsonify({
                'success': False,
                'error': '任务结果文件不存在'
            }), 404
        
        # 读取结果
        json_path = os.path.join(output_dir, json_file)
        with open(json_path, 'r', encoding='utf-8') as f:
            result = json.load(f)
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'status': 'completed',
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取任务状态失败: {str(e)}'
        }), 500

@app.route('/api/config', methods=['GET'])
def get_config():
    """获取当前配置"""
    try:
        config = get_config_manager()
        
        return jsonify({
            'success': True,
            'config': {
                'speaker_diarization_method': config.get('speaker_diarization.method'),
                'device': config.get('model.device'),
                'model_path': config.get('model.path'),
                'advanced_config': config.get('speaker_diarization.advanced_config')
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取配置失败: {str(e)}'
        }), 500

@app.route('/api/config', methods=['POST'])
def update_config():
    """更新配置"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': '未提供配置数据'
            }), 400
        
        config = get_config_manager()
        
        # 更新说话人分离方法
        if 'speaker_diarization_method' in data:
            method = data['speaker_diarization_method']
            if method not in SUPPORTED_METHODS:
                return jsonify({
                    'success': False,
                    'error': f'不支持的说话人分离方法: {method}'
                }), 400
            config.set('speaker_diarization.method', method)
        
        # 更新设备
        if 'device' in data:
            config.set('model.device', data['device'])
        
        return jsonify({
            'success': True,
            'message': '配置更新成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'更新配置失败: {str(e)}'
        }), 500

@app.errorhandler(413)
def too_large(e):
    """文件过大错误处理"""
    return jsonify({
        'success': False,
        'error': '文件过大，最大支持100MB'
    }), 413

@app.errorhandler(404)
def not_found(e):
    """404错误处理"""
    return jsonify({
        'success': False,
        'error': '接口不存在'
    }), 404

@app.errorhandler(500)
def internal_error(e):
    """500错误处理"""
    return jsonify({
        'success': False,
        'error': '服务器内部错误'
    }), 500

def cleanup_old_files():
    """清理旧文件"""
    try:
        # 清理超过24小时的文件
        import time
        current_time = time.time()
        
        for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER']]:
            if os.path.exists(folder):
                for item in os.listdir(folder):
                    item_path = os.path.join(folder, item)
                    if os.path.isdir(item_path):
                        # 检查文件夹修改时间
                        if current_time - os.path.getmtime(item_path) > 24 * 3600:
                            shutil.rmtree(item_path)
                    elif os.path.isfile(item_path):
                        # 检查文件修改时间
                        if current_time - os.path.getmtime(item_path) > 24 * 3600:
                            os.remove(item_path)
    except Exception as e:
        print(f"清理文件失败: {e}")

if __name__ == '__main__':
    # 创建必要的目录
    create_directories()
    
    # 清理旧文件
    cleanup_old_files()
    
    print("=== 说话人分离服务API ===")
    print("支持的说话人分离方法:")
    for method, info in SUPPORTED_METHODS.items():
        print(f"  {method}: {info['name']} - {info['description']}")
    
    print(f"\nAPI接口:")
    print(f"  GET  /api/health - 健康检查")
    print(f"  GET  /api/methods - 获取支持的方法")
    print(f"  GET  /api/methods/<method> - 获取方法详情")
    print(f"  POST /api/transcribe - 音频转写")
    print(f"  GET  /api/download/<task_id>/<format> - 下载结果")
    print(f"  GET  /api/task/<task_id> - 获取任务状态")
    print(f"  GET  /api/config - 获取配置")
    print(f"  POST /api/config - 更新配置")
    
    print(f"\n启动服务...")
    app.run(host='0.0.0.0', port=5000, debug=True)
