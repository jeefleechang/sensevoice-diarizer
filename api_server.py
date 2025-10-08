"""
SenseVoice音频转写API服务
提供HTTP API接口用于音频转写
"""

import os
import json
import tempfile
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
from transcription_service import SenseVoiceTranscriptionService
import traceback

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# 全局服务实例
transcription_service = None

def init_service():
    """初始化转写服务"""
    global transcription_service
    try:
        transcription_service = SenseVoiceTranscriptionService()
        return True
    except Exception as e:
        print(f"服务初始化失败: {e}")
        return False

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "service": "SenseVoice Transcription API",
        "version": "1.0.0"
    })

@app.route('/transcribe', methods=['POST'])
def transcribe_audio():
    """
    音频转写接口
    
    请求参数:
    - audio_file: 音频文件 (multipart/form-data)
    - output_dir: 输出目录 (可选，默认: transcription_results)
    - model_path: 模型路径 (可选，默认: models/sensevoice/large)
    
    返回:
    - success: 是否成功
    - message: 消息
    - files: 生成的文件路径
    - statistics: 统计信息
    """
    try:
        # 检查是否有文件上传
        if 'audio_file' not in request.files:
            return jsonify({
                "success": False,
                "message": "未找到音频文件"
            }), 400
        
        file = request.files['audio_file']
        if file.filename == '':
            return jsonify({
                "success": False,
                "message": "未选择文件"
            }), 400
        
        # 获取参数
        output_dir = request.form.get('output_dir', 'transcription_results')
        model_path = request.form.get('model_path', 'models/sensevoice/large')
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{secure_filename(file.filename)}") as temp_file:
            file.save(temp_file.name)
            temp_audio_path = temp_file.name
        
        try:
            # 处理音频
            result = transcription_service.process_audio(temp_audio_path, output_dir)
            
            # 清理临时文件
            os.unlink(temp_audio_path)
            
            return jsonify(result)
            
        except Exception as e:
            # 确保清理临时文件
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
            raise e
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"处理失败: {str(e)}",
            "traceback": traceback.format_exc()
        }), 500

@app.route('/transcribe/path', methods=['POST'])
def transcribe_by_path():
    """
    通过文件路径转写音频
    
    请求参数 (JSON):
    - audio_path: 音频文件路径
    - output_dir: 输出目录 (可选，默认: transcription_results)
    - model_path: 模型路径 (可选，默认: models/sensevoice/large)
    
    返回:
    - success: 是否成功
    - message: 消息
    - files: 生成的文件路径
    - statistics: 统计信息
    """
    try:
        data = request.get_json()
        
        if not data or 'audio_path' not in data:
            return jsonify({
                "success": False,
                "message": "缺少audio_path参数"
            }), 400
        
        audio_path = data['audio_path']
        output_dir = data.get('output_dir', 'transcription_results')
        model_path = data.get('model_path', 'models/sensevoice/large')
        
        # 检查文件是否存在
        if not os.path.exists(audio_path):
            return jsonify({
                "success": False,
                "message": f"音频文件不存在: {audio_path}"
            }), 400
        
        # 处理音频
        result = transcription_service.process_audio(audio_path, output_dir)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"处理失败: {str(e)}",
            "traceback": traceback.format_exc()
        }), 500

@app.route('/download/<path:filename>')
def download_file(filename):
    """下载生成的文件"""
    try:
        # 安全检查文件名
        safe_filename = secure_filename(filename)
        if not safe_filename:
            return jsonify({"error": "无效的文件名"}), 400
        
        # 构建文件路径
        file_path = os.path.join('transcription_results', safe_filename)
        
        if not os.path.exists(file_path):
            return jsonify({"error": "文件不存在"}), 404
        
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        return jsonify({
            "error": f"下载失败: {str(e)}"
        }), 500

@app.route('/files', methods=['GET'])
def list_files():
    """列出所有生成的文件"""
    try:
        output_dir = request.args.get('output_dir', 'transcription_results')
        
        if not os.path.exists(output_dir):
            return jsonify({"files": []})
        
        files = []
        for filename in os.listdir(output_dir):
            file_path = os.path.join(output_dir, filename)
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                files.append({
                    "filename": filename,
                    "size": stat.st_size,
                    "modified": stat.st_mtime,
                    "download_url": f"/download/{filename}"
                })
        
        return jsonify({"files": files})
        
    except Exception as e:
        return jsonify({
            "error": f"获取文件列表失败: {str(e)}"
        }), 500

@app.route('/config', methods=['GET'])
def get_config():
    """获取当前配置"""
    return jsonify({
        "model_path": transcription_service.model_path if transcription_service else "未初始化",
        "supported_formats": [".mp3", ".wav", ".m4a", ".flac", ".ogg"],
        "max_file_size": "100MB"
    })

@app.errorhandler(413)
def too_large(e):
    """文件过大错误处理"""
    return jsonify({
        "success": False,
        "message": "文件过大，最大支持100MB"
    }), 413

@app.errorhandler(404)
def not_found(e):
    """404错误处理"""
    return jsonify({
        "success": False,
        "message": "接口不存在"
    }), 404

@app.errorhandler(500)
def internal_error(e):
    """500错误处理"""
    return jsonify({
        "success": False,
        "message": "服务器内部错误"
    }), 500

if __name__ == '__main__':
    print("启动SenseVoice音频转写API服务...")
    
    # 初始化服务
    if not init_service():
        print("服务初始化失败，退出")
        exit(1)
    
    print("服务初始化成功")
    print("API接口:")
    print("  POST /transcribe - 上传音频文件进行转写")
    print("  POST /transcribe/path - 通过文件路径转写")
    print("  GET /files - 列出生成的文件")
    print("  GET /download/<filename> - 下载文件")
    print("  GET /health - 健康检查")
    print("  GET /config - 获取配置信息")
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5000, debug=True)

