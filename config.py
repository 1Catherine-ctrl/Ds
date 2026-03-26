"""
配置模块 - 集中管理所有配置参数
作用：方便后续调整模型参数、API设置、行为规则等
"""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ModelConfig:
    """模型参数配置"""
    # 模型选择
    model_name: str = "deepseek-chat"
    # 生成参数
    temperature: float = 0.6  # 温度：越高越随机，越低越确定
    max_tokens: int = 1000  # 最大输出长度
    top_p: float = 0.95  # 核采样
    frequency_penalty: float = 0.0  # 频率惩罚
    presence_penalty: float = 0.0  # 存在惩罚
    system_prompt: str = ("你是一个专业的智能助手，专门帮助学生解决问题。你的职责：/n"
                          "1. 耐心解答学习疑问/n"
                          "2. 提供清晰准确的知识讲解/n"
                          "3. 引导学生独立思考/n"
                          "4. 鼓励学生，培养学习兴趣请用友好、鼓励的语气与学生交流，保持专业和耐心。")

@dataclass
class APIConfig:
    """API连接配置"""
    base_url: str = "https://api.deepseek.com/v1/chat/completions"
    api_key: str = os.environ.get("DEEPSEEK_API_KEY", "sk-c6f619c4ae94459cbc0fa97f53490c76")
    timeout_connect: int = 10  # 连接超时（秒）
    timeout_read: int = 60  # 读取超时（秒）
    max_retries: int = 3  # 最大重试次数


@dataclass
class SessionConfig:
    """会话配置"""
    max_history_length: int = 20  # 最大历史对话轮数
    auto_save: bool = False  # 是否自动保存会话


@dataclass
class AppConfig:
    """应用总配置"""
    model: ModelConfig = field(default_factory=ModelConfig)
    api: APIConfig = field(default_factory=APIConfig)
    session: SessionConfig = field(default_factory=SessionConfig)
    show_usage: bool = True  # 是否显示token使用量


# 全局配置实例
config = AppConfig()


def load_config_from_env():
    """从环境变量加载配置"""
    if os.environ.get("DEEPSEEK_API_KEY"):
        config.api.api_key = os.environ.get("DEEPSEEK_API_KEY")
    if os.environ.get("DEEPSEEK_MODEL"):
        config.model.model_name = os.environ.get("DEEPSEEK_MODEL")
    if os.environ.get("DEEPSEEK_TEMPERATURE"):
        config.model.temperature = float(os.environ.get("DEEPSEEK_TEMPERATURE"))


load_config_from_env()