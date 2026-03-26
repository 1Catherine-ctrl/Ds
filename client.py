"""
API客户端模块 - 封装DeepSeek API调用
作用：负责与DeepSeek API通信，支持流式和非流式调用
"""

import time
import json
import requests
from typing import Generator, Optional, List, Dict, Union

from config import config
from errors import APIError, handle_exception, ErrorType


class DeepSeekClient:
    """DeepSeek API客户端"""

    def __init__(self):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.config.api.api_key}",
            "Content-Type": "application/json"
        })

    def _build_messages(self, user_message: str, history: List[Dict] = None) -> List[Dict]:
        """构建消息列表"""
        messages = [{"role": "system", "content": self.config.model.system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_message})
        return messages

    def _get_payload(self, messages: List[Dict], stream: bool = True) -> Dict:
        """构建请求体"""
        return {
            "model": self.config.model.model_name,
            "messages": messages,
            "temperature": self.config.model.temperature,
            "max_tokens": self.config.model.max_tokens,
            "top_p": self.config.model.top_p,
            "frequency_penalty": self.config.model.frequency_penalty,
            "presence_penalty": self.config.model.presence_penalty,
            "stream": stream
        }

    def chat_stream(self, message: str, history: List[Dict] = None) -> Generator[
        Union[str, Dict, APIError], None, None]:
        """
        流式对话
        返回生成器，依次产出：
        - str: 内容片段
        - dict: 最后产出的使用统计
        - APIError: 错误时产出
        """
        messages = self._build_messages(message, history)
        payload = self._get_payload(messages, stream=True)

        for attempt in range(self.config.api.max_retries):
            try:
                response = self.session.post(
                    self.config.api.base_url,
                    json=payload,
                    timeout=(self.config.api.timeout_connect, self.config.api.timeout_read),
                    stream=True
                )

                if response.status_code != 200:
                    if response.status_code == 429:
                        retry_after = int(response.headers.get('Retry-After', 30))
                        raise APIError(ErrorType.RATE_LIMIT, "请求频率超限",
                                       status_code=429, retry_after=retry_after)
                    else:
                        raise APIError(ErrorType.API, f"API返回状态码: {response.status_code}",
                                       status_code=response.status_code)

                full_content = ""
                usage = None

                for line in response.iter_lines():
                    if not line:
                        continue

                    line = line.decode('utf-8')
                    if not line.startswith('data: '):
                        continue

                    data_str = line[6:]
                    if data_str == '[DONE]':
                        break

                    try:
                        chunk = json.loads(data_str)
                        if 'choices' in chunk and chunk['choices']:
                            delta = chunk['choices'][0].get('delta', {})
                            if 'content' in delta:
                                content_piece = delta['content']
                                full_content += content_piece
                                yield content_piece

                        if 'usage' in chunk:
                            usage = chunk['usage']
                    except json.JSONDecodeError:
                        continue

                yield usage
                return

            except requests.exceptions.RequestException as e:
                error = handle_exception(e)
                if not error.should_retry() or attempt == self.config.api.max_retries - 1:
                    yield error
                    return
                time.sleep(2 ** attempt)
            except Exception as e:
                yield handle_exception(e)
                return

    def chat_sync(self, message: str, history: List[Dict] = None) -> tuple:
        """
        同步对话（非流式）
        返回: (内容, 使用统计) 或抛出异常
        """
        messages = self._build_messages(message, history)
        payload = self._get_payload(messages, stream=False)

        for attempt in range(self.config.api.max_retries):
            try:
                response = self.session.post(
                    self.config.api.base_url,
                    json=payload,
                    timeout=(self.config.api.timeout_connect, self.config.api.timeout_read)
                )

                if response.status_code != 200:
                    if response.status_code == 429:
                        retry_after = int(response.headers.get('Retry-After', 30))
                        raise APIError(ErrorType.RATE_LIMIT, "请求频率超限",
                                       status_code=429, retry_after=retry_after)
                    else:
                        raise APIError(ErrorType.API, f"API返回状态码: {response.status_code}",
                                       status_code=response.status_code)

                data = response.json()
                content = data['choices'][0]['message']['content']
                usage = data.get('usage', {})
                return content, usage

            except requests.exceptions.RequestException as e:
                error = handle_exception(e)
                if not error.should_retry() or attempt == self.config.api.max_retries - 1:
                    raise error
                time.sleep(2 ** attempt)

    def close(self):
        """关闭会话"""
        self.session.close()