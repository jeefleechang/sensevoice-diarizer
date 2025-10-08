#!/usr/bin/env python3
"""
完整版说话人分离Web界面
包含高级说话人分离功能
"""

import os
import json
import uuid
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, send_file, redirect, url_for
from werkzeug.utils import secure_filename
import tempfile

app = Flask(__name__)

# 配置
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
app.config['UPLOAD_FOLDER'] = 'web_uploads'
app.config['OUTPUT_FOLDER'] = 'web_outputs'

# 支持的文件格式
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'm4a', 'flac', 'aac', 'ogg'}

# 支持的说话人分离方法
SUPPORTED_METHODS = {
    'advanced': {
        'name': '高级方法',
        'description': '使用CAM++/3D-Speaker等深度学习模型进行说话人分离',
        'features': ['VAD检测', '深度学习分离', '高精度识别', '多说话人支持'],
        'icon': '🚀'
    },
    'keyword_matching': {
        'name': '关键词匹配',
        'description': '基于预定义关键词进行客服和客户角色识别',
        'features': ['快速处理', '稳定可靠', '角色识别', '轻量级'],
        'icon': '⚡'
    },
    'hybrid': {
        'name': '混合方法',
        'description': '优先使用高级方法，失败时自动回退到关键词匹配',
        'features': ['智能选择', '自动回退', '最佳兼容性', '高成功率'],
        'icon': '🔄'
    }
}

# HTML模板
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>说话人分离服务 - 完整版</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5em;
        }
        .header p {
            margin: 10px 0 0 0;
            opacity: 0.9;
        }
        .content {
            padding: 30px;
        }
        .upload-area {
            border: 2px dashed #ddd;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            margin: 20px 0;
            transition: all 0.3s ease;
        }
        .upload-area:hover {
            border-color: #667eea;
            background: #f8f9ff;
        }
        .upload-area.dragover {
            border-color: #667eea;
            background: #f0f4ff;
        }
        .file-input {
            display: none;
        }
        .upload-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        .upload-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        .method-selection {
            margin: 20px 0;
        }
        .method-card {
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            padding: 20px;
            margin: 10px 0;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .method-card:hover {
            border-color: #667eea;
            background: #f8f9ff;
        }
        .method-card.selected {
            border-color: #667eea;
            background: #f0f4ff;
        }
        .method-title {
            font-size: 1.2em;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .method-description {
            color: #666;
            margin-bottom: 10px;
        }
        .method-features {
            font-size: 0.9em;
            color: #888;
        }
        .process-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 18px;
            width: 100%;
            margin: 20px 0;
            transition: all 0.3s ease;
        }
        .process-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        .process-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        .result-area {
            margin-top: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
            display: none;
        }
        .result-item {
            margin: 10px 0;
            padding: 10px;
            background: white;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }
        .download-btn {
            background: #28a745;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
            text-decoration: none;
            display: inline-block;
        }
        .download-btn:hover {
            background: #218838;
        }
        .loading {
            text-align: center;
            padding: 20px;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .success {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .method-info {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
            border-left: 4px solid #2196f3;
        }
        .footer {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
            margin-top: 30px;
        }
        .footer p {
            margin: 0;
            font-size: 0.9em;
            opacity: 0.9;
        }
        .studio-name {
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎤 说话人分离服务</h1>
            <p>完整版 - 支持高级说话人分离功能</p>
        </div>
        
        <div class="content">
            <div class="upload-area" id="uploadArea">
                <p>📁 点击选择音频文件或拖拽文件到此处</p>
                <input type="file" id="fileInput" class="file-input" accept=".wav,.mp3,.m4a,.flac,.aac,.ogg">
                <button class="upload-btn" onclick="document.getElementById('fileInput').click()">
                    选择文件
                </button>
                <p style="margin-top: 10px; color: #666; font-size: 0.9em;">
                    支持格式: WAV, MP3, M4A, FLAC, AAC, OGG
                </p>
            </div>
            
            <div class="method-selection">
                <h3>选择说话人分离方法</h3>
                {% for method, info in methods.items() %}
                <div class="method-card" data-method="{{ method }}">
                    <div class="method-title">{{ info.icon }} {{ info.name }}</div>
                    <div class="method-description">{{ info.description }}</div>
                    <div class="method-features">{{ info.features | join(' • ') }}</div>
                </div>
                {% endfor %}
            </div>
            
            <div class="method-info" id="methodInfo" style="display: none;">
                <h4>方法说明</h4>
                <p id="methodDescription"></p>
            </div>
            
            <button class="process-btn" id="processBtn" onclick="processAudio()">
                开始转写
            </button>
            
            <div class="result-area" id="resultArea">
                <h3>转写结果</h3>
                <div id="resultContent"></div>
            </div>
        </div>
        
        <div class="footer">
            <div class="studio-name">时震工作室出品</div>
            <p>专业的说话人分离与语音转写服务</p>
        </div>
    </div>

    <script>
        let selectedFile = null;
        let selectedMethod = 'hybrid'; // 默认选择混合方法

        // 初始化
        document.addEventListener('DOMContentLoaded', function() {
            // 默认选择混合方法
            selectMethod('hybrid');
        });

        // 方法选择处理
        function selectMethod(method) {
            selectedMethod = method;
            
            // 更新UI
            document.querySelectorAll('.method-card').forEach(card => {
                card.classList.remove('selected');
            });
            document.querySelector(`[data-method="${method}"]`).classList.add('selected');
            
            // 显示方法信息
            const methods = {{ methods | tojson }};
            const methodInfo = methods[method];
            document.getElementById('methodDescription').textContent = methodInfo.description;
            document.getElementById('methodInfo').style.display = 'block';
        }

        // 文件选择处理
        document.getElementById('fileInput').addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                selectedFile = file;
                document.getElementById('uploadArea').innerHTML = `
                    <p>✅ 已选择文件: ${file.name}</p>
                    <p style="color: #666; font-size: 0.9em;">大小: ${(file.size / 1024 / 1024).toFixed(2)} MB</p>
                    <button class="upload-btn" onclick="document.getElementById('fileInput').click()">
                        重新选择
                    </button>
                `;
            }
        });

        // 方法卡片点击事件
        document.querySelectorAll('.method-card').forEach(card => {
            card.addEventListener('click', function() {
                const method = this.dataset.method;
                selectMethod(method);
            });
        });

        // 拖拽处理
        const uploadArea = document.getElementById('uploadArea');
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                selectedFile = files[0];
                document.getElementById('fileInput').files = files;
                document.getElementById('uploadArea').innerHTML = `
                    <p>✅ 已选择文件: ${files[0].name}</p>
                    <p style="color: #666; font-size: 0.9em;">大小: ${(files[0].size / 1024 / 1024).toFixed(2)} MB</p>
                    <button class="upload-btn" onclick="document.getElementById('fileInput').click()">
                        重新选择
                    </button>
                `;
            }
        });

        // 处理音频
        async function processAudio() {
            if (!selectedFile) {
                alert('请先选择音频文件');
                return;
            }

            const processBtn = document.getElementById('processBtn');
            const resultArea = document.getElementById('resultArea');
            const resultContent = document.getElementById('resultContent');

            // 显示加载状态
            processBtn.disabled = true;
            processBtn.textContent = '处理中...';
            resultArea.style.display = 'block';
            resultContent.innerHTML = `
                <div class="loading">
                    <div class="spinner"></div>
                    <p>正在处理音频文件，请稍候...</p>
                    <p style="color: #666; font-size: 0.9em;">使用方法: ${selectedMethod}</p>
                </div>
            `;

            try {
                const formData = new FormData();
                formData.append('file', selectedFile);
                formData.append('method', selectedMethod);
                formData.append('output_format', 'all');

                const response = await fetch('/api/transcribe', {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();

                if (result.success) {
                    resultContent.innerHTML = `
                        <div class="success">
                            <h4>✅ 转写完成!</h4>
                            <p>处理方法: ${result.method_name}</p>
                            <p>总分段数: ${result.total_segments}</p>
                            <p>说话人: ${result.speakers.join(', ')}</p>
                            <p>音频时长: ${result.audio_duration.toFixed(2)}秒</p>
                            <p>平均音量: ${result.avg_volume.toFixed(1)}%</p>
                            <p>情感识别: ${result.emotions.join(', ')}</p>
                        </div>
                        <div style="margin-top: 20px;">
                            <h4>下载结果文件:</h4>
                            ${result.files.json ? `<a href="${result.files.json}" class="download-btn">📄 JSON格式</a>` : ''}
                            ${result.files.txt ? `<a href="${result.files.txt}" class="download-btn">📝 TXT格式</a>` : ''}
                            ${result.files.srt ? `<a href="${result.files.srt}" class="download-btn">🎬 SRT格式</a>` : ''}
                        </div>
                    `;
                } else {
                    resultContent.innerHTML = `
                        <div class="error">
                            <h4>❌ 转写失败</h4>
                            <p>错误信息: ${result.error}</p>
                        </div>
                    `;
                }
            } catch (error) {
                resultContent.innerHTML = `
                    <div class="error">
                        <h4>❌ 请求失败</h4>
                        <p>错误信息: ${error.message}</p>
                    </div>
                `;
            } finally {
                processBtn.disabled = false;
                processBtn.textContent = '开始转写';
            }
        }
    </script>
</body>
</html>
'''

def create_directories():
    """创建必要的目录"""
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

def save_txt_format(result, file_path):
    """保存TXT格式的转写结果"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("=== 说话人分离转写结果 ===\n\n")
            
            # 基本信息
            f.write(f"音频文件: {result.get('audio_file', 'N/A')}\n")
            f.write(f"处理时间: {result.get('processing_time', 'N/A')}\n")
            f.write(f"处理方法: {result.get('method', 'N/A')}\n")
            f.write(f"总分段数: {result.get('total_segments', 0)}\n")
            
            # 统计信息
            stats = result.get('statistics', {})
            f.write(f"说话人: {', '.join(stats.get('speakers', {}).keys())}\n")
            f.write(f"情感: {', '.join(stats.get('emotions', []))}\n")
            f.write(f"平均音量: {stats.get('avg_volume', 0):.1f}%\n")
            f.write(f"音频时长: {stats.get('audio_duration', 0):.2f}秒\n\n")
            
            # 分段内容
            f.write("=== 分段内容 ===\n\n")
            segments = result.get('segments', [])
            for i, seg in enumerate(segments, 1):
                f.write(f"分段 {i}:\n")
                f.write(f"  时间: {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s\n")
                f.write(f"  说话人: {seg.get('speaker', 'UNKNOWN')}\n")
                f.write(f"  情感: {seg.get('emotion', 'UNKNOWN')}\n")
                f.write(f"  音量: {seg.get('volume_info', {}).get('volume_description', 'N/A')}\n")
                f.write(f"  文本: {seg.get('text', '')}\n\n")
            
            # 原始转写文本
            raw_text = result.get('raw_transcription', '')
            if raw_text:
                f.write("=== 原始转写文本 ===\n\n")
                f.write(raw_text)
    except Exception as e:
        print(f"- 保存TXT格式失败: {e}")

def save_srt_format(result, file_path):
    """保存SRT格式的转写结果"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            segments = result.get('segments', [])
            for i, seg in enumerate(segments, 1):
                start_time = seg.get('start_time', 0)
                end_time = seg.get('end_time', 0)
                text = seg.get('text', '').strip()
                
                if text:  # 只保存有文本的分段
                    # 转换时间格式
                    start_srt = format_time_srt(start_time)
                    end_srt = format_time_srt(end_time)
                    
                    f.write(f"{i}\n")
                    f.write(f"{start_srt} --> {end_srt}\n")
                    f.write(f"[{seg.get('speaker', 'UNKNOWN')}] {text}\n\n")
    except Exception as e:
        print(f"- 保存SRT格式失败: {e}")

def format_time_srt(seconds):
    """将秒数转换为SRT时间格式"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

@app.route('/')
def index():
    """主页"""
    return render_template_string(HTML_TEMPLATE, methods=SUPPORTED_METHODS)

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    """音频转写接口"""
    try:
        # 检查文件
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '未提供音频文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': '未选择文件'}), 400
        
        # 检查文件格式
        if not file.filename.lower().split('.')[-1] in ALLOWED_EXTENSIONS:
            return jsonify({'success': False, 'error': f'不支持的文件格式。支持格式: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
        
        # 获取参数
        method = request.form.get('method', 'hybrid')
        output_format = request.form.get('output_format', 'all')
        
        # 验证方法
        if method not in SUPPORTED_METHODS:
            return jsonify({'success': False, 'error': f'不支持的说话人分离方法: {method}'}), 400
        
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 保存上传的文件
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{task_id}_{filename}")
        file.save(file_path)
        
        # 创建输出目录
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], task_id)
        os.makedirs(output_dir, exist_ok=True)
        
        # 使用混合转写服务
        from hybrid_transcription_service import HybridTranscriptionService
        
        print(f"+ 开始处理音频: {filename}")
        print(f"+ 使用方法: {method}")
        
        # 创建转写服务
        service = HybridTranscriptionService()
        
        # 切换说话人分离方法
        service.switch_diarization_method(method)
        
        # 处理音频
        result = service.process_audio(file_path, output_dir)
        
        if not result.get('success'):
            return jsonify({'success': False, 'error': result.get('message', '转写失败')}), 500
        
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
            response_data['files']['json'] = f"/download/{task_id}/json"
        
        if output_format in ['txt', 'all']:
            txt_file = f"{task_id}_result.txt"
            txt_path = os.path.join(output_dir, txt_file)
            save_txt_format(result, txt_path)
            response_data['files']['txt'] = f"/download/{task_id}/txt"
        
        if output_format in ['srt', 'all']:
            srt_file = f"{task_id}_result.srt"
            srt_path = os.path.join(output_dir, srt_file)
            save_srt_format(result, srt_path)
            response_data['files']['srt'] = f"/download/{task_id}/srt"
        
        # 清理上传的文件
        if os.path.exists(file_path):
            os.remove(file_path)
        
        print(f"+ 处理完成: {task_id}")
        return jsonify(response_data)
        
    except Exception as e:
        print(f"- 处理异常: {e}")
        return jsonify({'success': False, 'error': f'处理异常: {str(e)}'}), 500

@app.route('/download/<task_id>/<format_type>')
def download_result(task_id, format_type):
    """下载转写结果文件"""
    try:
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], task_id)
        
        if not os.path.exists(output_dir):
            return jsonify({'success': False, 'error': '任务不存在或已过期'}), 404
        
        # 查找文件
        files = os.listdir(output_dir)
        target_file = None
        
        for file in files:
            if file.endswith(f'.{format_type}'):
                target_file = file
                break
        
        if not target_file:
            return jsonify({'success': False, 'error': f'未找到{format_type}格式的文件'}), 404
        
        file_path = os.path.join(output_dir, target_file)
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=f"{task_id}_result.{format_type}",
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': f'下载失败: {str(e)}'}), 500

if __name__ == '__main__':
    # 创建必要的目录
    create_directories()
    
    print("=== 说话人分离Web服务 - 完整版 ===")
    print("访问地址: http://localhost:5000")
    print("支持的说话人分离方法:")
    for method, info in SUPPORTED_METHODS.items():
        print(f"  {method}: {info['name']} - {info['description']}")
    
    app.run(host='127.0.0.1', port=5000, debug=False)
