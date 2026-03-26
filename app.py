"""
API服务 - 将DeepSeek助手变成可以被网络调用的接口
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify
from flask_cors import CORS

from config import config
from client import DeepSeekClient
from errors import APIError
from session import session_manager

# 创建Web服务
app = Flask(__name__)
CORS(app)  # 允许其他程序调用

# 创建助手客户端
client = DeepSeekClient()


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查 - 测试服务是否运行"""
    return jsonify({
        "status": "ok",
        "message": "DeepSeek助手服务正常运行"
    })


@app.route('/chat', methods=['POST'])
def chat():
    """
    对话接口 - 主要功能
    使用方式：发送POST请求，携带JSON数据 {"message": "你的问题"}
    """
    try:
        # 获取请求中的问题
        data = request.get_json()
        message = data.get('message', '').strip()

        if not message:
            return jsonify({"error": "问题不能为空"}), 400

        # 获取或创建会话（保持对话上下文）
        session = session_manager.get_current()

        # 调用DeepSeek获取回答
        response_text, usage = client.chat_sync(message, session.get_history())

        # 保存对话记录
        session.add_turn(message, response_text, usage)

        # 返回结果
        return jsonify({
            "response": response_text,
            "usage": usage,
            "session_id": session.session_id
        })

    except APIError as e:
        return jsonify({"error": e.user_message()}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # 检查API密钥
    if not config.api.api_key:
        print("错误: 未设置API密钥")
        print("请在 config.py 中设置 api_key")
    else:
        print("=" * 50)
        print("DeepSeek API 服务已启动")
        print("访问地址: http://127.0.0.1:5000")
        print("测试方法: 打开浏览器访问 http://127.0.0.1:5000/health")
        print("=" * 50)

        # 启动Web服务
        app.run(
            host='0.0.0.0',  # 允许其他电脑访问
            port=5000,       # 端口号
            debug=True       # 调试模式
        )