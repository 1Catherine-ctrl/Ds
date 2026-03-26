"""
导出模块 - 将对话数据导出为微调格式
作用：收集对话数据，转换为可用于模型微调的格式
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional

from session import session_manager



class DataExporter:
    """数据导出器"""

    def __init__(self, export_dir: str = "export_data"):
        self.export_dir = export_dir
        os.makedirs(export_dir, exist_ok=True)

    def to_openai_format(self, conversations: List[Dict]) -> List[Dict]:
        """
        转换为OpenAI微调格式
        格式: {"messages": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
        """
        result = []
        for conv in conversations:
            result.append({
                "messages": [
                    {"role": "user", "content": conv["user"]},
                    {"role": "assistant", "content": conv["assistant"]}
                ]
            })
        return result

    def to_alpaca_format(self, conversations: List[Dict]) -> List[Dict]:
        """
        转换为Alpaca微调格式
        格式: {"instruction": "...", "input": "...", "output": "..."}
        """
        return [
            {
                "instruction": "请回答以下学习问题",
                "input": conv["user"],
                "output": conv["assistant"]
            }
            for conv in conversations
        ]

    def export_current(self, formats: List[str] = ["openai", "alpaca"]) -> Optional[str]:
        """
        导出当前会话数据
        formats: 导出格式列表，支持 openai, alpaca
        """
        session = session_manager.get_current()
        turns = session.get_turns()

        if not turns:
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_id = session.session_id

        for fmt in formats:
            if fmt == "openai":
                data = self.to_openai_format(turns)
                filename = os.path.join(self.export_dir, f"openai_{session_id}_{timestamp}.jsonl")
                with open(filename, 'w', encoding='utf-8') as f:
                    for item in data:
                        f.write(json.dumps(item, ensure_ascii=False) + '\n')
                print(f"OpenAI格式已导出: {filename} ({len(data)}条)")

            elif fmt == "alpaca":
                data = self.to_alpaca_format(turns)
                filename = os.path.join(self.export_dir, f"alpaca_{session_id}_{timestamp}.json")
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"Alpaca格式已导出: {filename} ({len(data)}条)")

        return self.export_dir

    def export_all(self, formats: List[str] = ["openai"]) -> None:
        """导出所有会话数据"""
        from .session import session_manager
        all_turns = []

        for sid, sess in session_manager._sessions.items():
            all_turns.extend(sess.get_turns())

        if not all_turns:
            print("没有数据可导出")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        for fmt in formats:
            if fmt == "openai":
                data = self.to_openai_format(all_turns)
                filename = os.path.join(self.export_dir, f"openai_all_{timestamp}.jsonl")
                with open(filename, 'w', encoding='utf-8') as f:
                    for item in data:
                        f.write(json.dumps(item, ensure_ascii=False) + '\n')
                print(f"OpenAI格式已导出: {filename} ({len(data)}条)")
# 全局导出器
exporter = DataExporter()