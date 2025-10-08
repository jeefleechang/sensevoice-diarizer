#!/usr/bin/env python3
"""
测试Web界面底部标识
"""

import requests
import time

def test_footer():
    """测试页面底部标识"""
    print("=== 测试Web界面底部标识 ===")
    
    try:
        # 等待服务启动
        time.sleep(2)
        
        # 请求页面
        response = requests.get("http://127.0.0.1:5000", timeout=10)
        
        if response.status_code == 200:
            content = response.text
            
            # 检查是否包含工作室标识
            if "时震工作室出品" in content:
                print("+ [OK] 找到工作室标识: 时震工作室出品")
            else:
                print("- [ERROR] 未找到工作室标识")
            
            if "专业的说话人分离与语音转写服务" in content:
                print("+ [OK] 找到服务描述")
            else:
                print("- [WARNING] 未找到服务描述")
            
            # 检查页面长度
            print(f"+ 页面内容长度: {len(content)} 字符")
            
            # 查找footer相关的内容
            if "footer" in content.lower():
                print("+ [OK] 找到footer样式")
            else:
                print("- [WARNING] 未找到footer样式")
                
        else:
            print(f"- [ERROR] 请求失败: {response.status_code}")
            
    except Exception as e:
        print(f"- [ERROR] 测试异常: {e}")

if __name__ == "__main__":
    test_footer()
