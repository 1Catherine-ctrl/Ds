"""
会话管理模块 - 管理对话历史和上下文
作用：维护对话记录，支持上下文对话，提供历史管理功能
"""

from typing import List, Dict, Optional
from datetime import datetime

from config import config


class ConversationSession:
    """对话会话"""

    def __init__(self, session_id: Optional[str] = None):
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self._history: List[Dict] = []  # API格式历史
        self._raw_turns: List[Dict] = []  # 原始对话记录
        self.total_tokens: int = 0
        self.question_count: int = 0
        self.created_at: datetime = datetime.now()
        self.last_activity: datetime = self.created_at

    def add_turn(self, user_message: str, assistant_response: str, usage: Dict):
        """添加一轮对话"""
        turn = {
            "user": user_message,
            "assistant": assistant_response,
            "usage": usage,
            "timestamp": datetime.now().isoformat()
        }
        self._raw_turns.append(turn)
        self.total_tokens += usage.get('total_tokens', 0)
        self.question_count += 1
        self.last_activity = datetime.now()

        # 更新API历史
        self._history.append({"role": "user", "content": user_message})
        self._history.append({"role": "assistant", "content": assistant_response})

        # 限制历史长度
        max_len = config.session.max_history_length
        if len(self._history) > max_len:
            self._history = self._history[-max_len:]

    def get_history(self) -> List[Dict]:
        """获取API格式的历史记录"""
        return self._history.copy()

    def get_turns(self) -> List[Dict]:
        """获取所有对话轮次"""
        return self._raw_turns.copy()

    def clear(self):
        """清空会话"""
        self._history = []
        self._raw_turns = []
        self.total_tokens = 0
        self.question_count = 0
        self.created_at = datetime.now()
        self.last_activity = self.created_at

    def get_stats(self) -> Dict:
        """获取会话统计"""
        return {
            "session_id": self.session_id,
            "question_count": self.question_count,
            "total_tokens": self.total_tokens,
            "duration_minutes": (datetime.now() - self.created_at).total_seconds() / 60
        }

    def export(self) -> List[Dict]:
        """导出对话数据（用于微调）"""
        return self._raw_turns.copy()


class SessionManager:
    """会话管理器（支持多会话）"""

    def __init__(self):
        self._sessions: Dict[str, ConversationSession] = {}
        self._current_id: Optional[str] = None

    def get_current(self) -> ConversationSession:
        """获取当前会话，不存在则创建"""
        if not self._current_id or self._current_id not in self._sessions:
            session = ConversationSession()
            self._sessions[session.session_id] = session
            self._current_id = session.session_id
        return self._sessions[self._current_id]

    def create_new(self) -> ConversationSession:
        """创建新会话"""
        session = ConversationSession()
        self._sessions[session.session_id] = session
        self._current_id = session.session_id
        return session

    def clear_current(self):
        """清空当前会话"""
        self.get_current().clear()

    def list_sessions(self) -> List[Dict]:
        """列出所有会话"""
        return [
            {"id": sid, "questions": sess.question_count,
             "created": sess.created_at.isoformat()}
            for sid, sess in self._sessions.items()
        ]


# 全局会话管理器
session_manager = SessionManager()