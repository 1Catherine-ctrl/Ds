import os
from dataclasses import dataclass, field

@dataclass
class ModelConfig:
    model_name: str = "deepseek-chat"
    temperature: float = 0.6
    max_tokens: int = 1000
    top_p: float = 0.95
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    
    system_prompt: str = """你是一个专业的智能助手，专门帮助学生解决问题。
你的职责：
1. 耐心解答学习疑问
2. 提供清晰准确的知识讲解
3. 引导学生独立思考
4. 鼓励学生，培养学习兴趣

请用友好、鼓励的语气与学生交流，保持专业和耐心。"""


@dataclass
class APIConfig:
    base_url: str = "https://api.deepseek.com/v1/chat/completions"
    # 从环境变量读取 API 密钥（Render 会设置这个）
    api_key: str = os.environ.get("DEEPSEEK_API_KEY", "")
    timeout_connect: int = 10
    timeout_read: int = 60
    max_retries: int = 3


@dataclass
class SessionConfig:
    max_history_length: int = 20


@dataclass
class AppConfig:
    model: ModelConfig = field(default_factory=ModelConfig)
    api: APIConfig = field(default_factory=APIConfig)
    session: SessionConfig = field(default_factory=SessionConfig)
    show_usage: bool = True


config = AppConfig()
