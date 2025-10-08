#!/usr/bin/env python3
"""
说话人分离Web界面
提供简单的Web界面供用户选择说话人分离方法
"""

import os
import json
import uuid
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, send_file, redirect, url_for
from werkzeug.utils import secure_filename
import tempfile

from hybrid_transcription_service import HybridTranscriptionService
from config_manager import get_config_manager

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
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>说话人分离服务</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .content {
            padding: 40px;
        }
        
        .upload-section {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 30px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        .file-input {
            display: none;
        }
        
        .file-label {
            display: inline-block;
            padding: 15px 30px;
            background: #007bff;
            color: white;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1.1em;
            transition: all 0.3s ease;
        }
        
        .file-label:hover {
            background: #0056b3;
            transform: translateY(-2px);
        }
        
        .file-info {
            margin-top: 15px;
            padding: 10px;
            background: #e9ecef;
            border-radius: 5px;
            display: none;
        }
        
        .methods-section {
            margin-bottom: 30px;
        }
        
        .methods-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .method-card {
            border: 2px solid #e9ecef;
            border-radius: 10px;
            padding: 20px;
            cursor: pointer;
            transition: all 0.3s ease;
            position: relative;
        }
        
        .method-card:hover {
            border-color: #007bff;
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0,123,255,0.1);
        }
        
        .method-card.selected {
            border-color: #007bff;
            background: #f8f9ff;
        }
        
        .method-card.selected::before {
            content: '✓';
            position: absolute;
            top: 15px;
            right: 15px;
            background: #007bff;
            color: white;
            width: 25px;
            height: 25px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
        }
        
        .method-icon {
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        .method-name {
            font-size: 1.3em;
            font-weight: bold;
            margin-bottom: 10px;
            color: #333;
        }
        
        .method-description {
            color: #666;
            margin-bottom: 15px;
            line-height: 1.5;
        }
        
        .method-features {
            list-style: none;
        }
        
        .method-features li {
            padding: 5px 0;
            color: #555;
        }
        
        .method-features li::before {
            content: '•';
            color: #007bff;
            font-weight: bold;
            margin-right: 8px;
        }
        
        .options-section {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 30px;
        }
        
        .options-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        
        .option-group {
            display: flex;
            flex-direction: column;
        }
        
        .option-group label {
            font-weight: bold;
            margin-bottom: 5px;
            color: #333;
        }
        
        .option-group select,
        .option-group input {
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 1em;
        }
        
        .checkbox-group {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .checkbox-group input[type="checkbox"] {
            width: 18px;
            height: 18px;
        }
        
        .submit-section {
            text-align: center;
        }
        
        .submit-btn {
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            font-size: 1.2em;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            margin: 10px;
        }
        
        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(40,167,69,0.3);
        }
        
        .submit-btn:disabled {
            background: #6c757d;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        
        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #007bff;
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
        
        .result-section {
            display: none;
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin-top: 20px;
        }
        
        .result-info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .result-item {
            background: white;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }
        
        .result-item .label {
            font-size: 0.9em;
            color: #666;
            margin-bottom: 5px;
        }
        
        .result-item .value {
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
        }
        
        .download-buttons {
            display: flex;
            gap: 10px;
            justify-content: center;
            flex-wrap: wrap;
        }
        
        .download-btn {
            background: #6c757d;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            text-decoration: none;
            transition: all 0.3s ease;
        }
        
        .download-btn:hover {
            background: #5a6268;
            transform: translateY(-2px);
        }
        
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            display: none;
        }
        
        .success {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            display: none;
        }
        
        @media (max-width: 768px) {
            .container {
                margin: 10px;
                border-radius: 10px;
            }
            
            .content {
                padding: 20px;
            }
            
            .methods-grid {
                grid-template-columns: 1fr;
            }
            
            .options-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎤 说话人分离服务</h1>
            <p>支持多种说话人分离方法，智能识别对话中的不同角色</p>
        </div>
        
        <div class="content">
            <form id="transcribeForm" enctype="multipart/form-data">
                <!-- 文件上传区域 -->
                <div class="upload-section">
                    <h3>📁 选择音频文件</h3>
                    <input type="file" id="audioFile" name="file" class="file-input" accept=".wav,.mp3,.m4a,.flac,.aac,.ogg" required>
                    <label for="audioFile" class="file-label">点击选择音频文件</label>
                    <div id="fileInfo" class="file-info"></div>
                </div>
                
                <!-- 方法选择区域 -->
                <div class="methods-section">
                    <h3>🔧 选择说话人分离方法</h3>
                    <div class="methods-grid">
                        {% for method_id, method_info in methods.items() %}
                        <div class="method-card" data-method="{{ method_id }}">
                            <div class="method-icon">{{ method_info.icon }}</div>
                            <div class="method-name">{{ method_info.name }}</div>
                            <div class="method-description">{{ method_info.description }}</div>
                            <ul class="method-features">
                                {% for feature in method_info.features %}
                                <li>{{ feature }}</li>
                                {% endfor %}
                            </ul>
                        </div>
                        {% endfor %}
                    </div>
                </div>
                
                <!-- 选项设置区域 -->
                <div class="options-section">
                    <h3>⚙️ 输出选项</h3>
                    <div class="options-grid">
                        <div class="option-group">
                            <label for="outputFormat">输出格式</label>
                            <select id="outputFormat" name="output_format">
                                <option value="json">JSON格式</option>
                                <option value="txt">TXT格式</option>
                                <option value="srt">SRT格式</option>
                                <option value="all">全部格式</option>
                            </select>
                        </div>
                        <div class="option-group">
                            <label for="includeVolume">包含音量分析</label>
                            <div class="checkbox-group">
                                <input type="checkbox" id="includeVolume" name="include_volume" checked>
                                <label for="includeVolume">是</label>
                            </div>
                        </div>
                        <div class="option-group">
                            <label for="includeEmotion">包含情感分析</label>
                            <div class="checkbox-group">
                                <input type="checkbox" id="includeEmotion" name="include_emotion" checked>
                                <label for="includeEmotion">是</label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- 提交按钮 -->
                <div class="submit-section">
                    <button type="submit" class="submit-btn" id="submitBtn">开始转写</button>
                </div>
            </form>
            
            <!-- 加载状态 -->
            <div id="loading" class="loading">
                <div class="spinner"></div>
                <p>正在处理音频文件，请稍候...</p>
            </div>
            
            <!-- 错误信息 -->
            <div id="error" class="error"></div>
            
            <!-- 成功信息 -->
            <div id="success" class="success"></div>
            
            <!-- 结果显示 -->
            <div id="result" class="result-section">
                <h3>📊 转写结果</h3>
                <div id="resultInfo" class="result-info"></div>
                <div id="downloadButtons" class="download-buttons"></div>
            </div>
        </div>
    </div>
    
    <script>
        // 默认选择第一个方法
        document.addEventListener('DOMContentLoaded', function() {
            const firstMethod = document.querySelector('.method-card');
            if (firstMethod) {
                firstMethod.classList.add('selected');
            }
        });
        
        // 文件选择处理
        document.getElementById('audioFile').addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const fileInfo = document.getElementById('fileInfo');
                fileInfo.innerHTML = `
                    <strong>已选择文件:</strong> ${file.name}<br>
                    <strong>文件大小:</strong> ${(file.size / (1024 * 1024)).toFixed(2)} MB<br>
                    <strong>文件类型:</strong> ${file.type || '未知'}
                `;
                fileInfo.style.display = 'block';
            }
        });
        
        // 方法选择处理
        document.querySelectorAll('.method-card').forEach(card => {
            card.addEventListener('click', function() {
                document.querySelectorAll('.method-card').forEach(c => c.classList.remove('selected'));
                this.classList.add('selected');
            });
        });
        
        // 表单提交处理
        document.getElementById('transcribeForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData();
            const fileInput = document.getElementById('audioFile');
            const selectedMethod = document.querySelector('.method-card.selected');
            
            if (!fileInput.files[0]) {
                showError('请选择音频文件');
                return;
            }
            
            if (!selectedMethod) {
                showError('请选择说话人分离方法');
                return;
            }
            
            formData.append('file', fileInput.files[0]);
            formData.append('method', selectedMethod.dataset.method);
            formData.append('output_format', document.getElementById('outputFormat').value);
            formData.append('include_volume', document.getElementById('includeVolume').checked);
            formData.append('include_emotion', document.getElementById('includeEmotion').checked);
            
            // 显示加载状态
            showLoading();
            
            // 发送请求
            fetch('/api/transcribe', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                hideLoading();
                if (data.success) {
                    showSuccess('转写完成！');
                    showResult(data);
                } else {
                    showError(data.error || '转写失败');
                }
            })
            .catch(error => {
                hideLoading();
                showError('网络错误: ' + error.message);
            });
        });
        
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('submitBtn').disabled = true;
            hideError();
            hideSuccess();
            hideResult();
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
            document.getElementById('submitBtn').disabled = false;
        }
        
        function showError(message) {
            const errorDiv = document.getElementById('error');
            errorDiv.textContent = message;
            errorDiv.style.display = 'block';
        }
        
        function hideError() {
            document.getElementById('error').style.display = 'none';
        }
        
        function showSuccess(message) {
            const successDiv = document.getElementById('success');
            successDiv.textContent = message;
            successDiv.style.display = 'block';
        }
        
        function hideSuccess() {
            document.getElementById('success').style.display = 'none';
        }
        
        function showResult(data) {
            const resultDiv = document.getElementById('result');
            const resultInfoDiv = document.getElementById('resultInfo');
            const downloadButtonsDiv = document.getElementById('downloadButtons');
            
            // 显示结果信息
            resultInfoDiv.innerHTML = `
                <div class="result-item">
                    <div class="label">处理方法</div>
                    <div class="value">${data.method_name}</div>
                </div>
                <div class="result-item">
                    <div class="label">总分段数</div>
                    <div class="value">${data.total_segments}</div>
                </div>
                <div class="result-item">
                    <div class="label">说话人</div>
                    <div class="value">${data.speakers.join(', ')}</div>
                </div>
                <div class="result-item">
                    <div class="label">音频时长</div>
                    <div class="value">${data.audio_duration.toFixed(1)}秒</div>
                </div>
                <div class="result-item">
                    <div class="label">平均音量</div>
                    <div class="value">${data.avg_volume.toFixed(1)}%</div>
                </div>
                <div class="result-item">
                    <div class="label">识别情感</div>
                    <div class="value">${data.emotions.join(', ')}</div>
                </div>
            `;
            
            // 显示下载按钮
            downloadButtonsDiv.innerHTML = '';
            for (const [format, url] of Object.entries(data.files)) {
                const button = document.createElement('a');
                button.href = url;
                button.className = 'download-btn';
                button.textContent = `下载${format.toUpperCase()}格式`;
                button.download = '';
                downloadButtonsDiv.appendChild(button);
            }
            
            resultDiv.style.display = 'block';
        }
        
        function hideResult() {
            document.getElementById('result').style.display = 'none';
        }
    </script>
</body>
</html>
"""

def allowed_file(filename):
    """检查文件格式是否支持"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def create_directories():
    """创建必要的目录"""
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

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
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': f'不支持的文件格式'}), 400
        
        # 获取参数
        method = request.form.get('method', 'keyword_matching')
        output_format = request.form.get('output_format', 'json')
        include_volume = request.form.get('include_volume', 'true').lower() == 'true'
        include_emotion = request.form.get('include_emotion', 'true').lower() == 'true'
        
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
            service._save_txt_format(result, txt_path)
            response_data['files']['txt'] = f"/download/{task_id}/txt"
        
        if output_format in ['srt', 'all']:
            srt_file = f"{task_id}_result.srt"
            srt_path = os.path.join(output_dir, srt_file)
            service._save_srt_format(result, srt_path)
            response_data['files']['srt'] = f"/download/{task_id}/srt"
        
        # 清理上传的文件
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify(response_data)
        
    except Exception as e:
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
    
    print("=== 说话人分离Web服务 ===")
    print("访问地址: http://localhost:5000")
    print("支持的说话人分离方法:")
    for method, info in SUPPORTED_METHODS.items():
        print(f"  {method}: {info['name']} - {info['description']}")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
